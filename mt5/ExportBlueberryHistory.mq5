//+------------------------------------------------------------------+
//| ExportBlueberryHistory.mq5                                       |
//|                                                                  |
//| One-shot SCRIPT (Zee 2026-12-09): extends Turtle TV's 4-year M15 |
//| data. Drag onto any chart in the BLUEBERRY terminal, click OK.   |
//|                                                                  |
//| Writes to Common\Files (same format as MT5's own exports):       |
//|  XAUUSD_ticks_<from>_<to>.csv  <DATE> <TIME> <BID> <ASK> ...     |
//|  XAUUSD_M1_<from>_<to>.csv     <DATE> <TIME> <OPEN> ... <SPREAD> |
//|  XAUUSD_M15_<from>_<to>.csv                                      |
//| Ticks are copied ONE DAY at a time (seven weeks in one           |
//| CopyTicksRange call can fail with 4407 / run out of memory).     |
//| Times are broker server time, as the existing exports.           |
//+------------------------------------------------------------------+
#property strict
#property script_show_inputs
#property version "1.00"

input string   InpSymbol = "XAUUSD";
input datetime InpFrom   = D'2026.10.20 00:00';
input datetime InpTo     = 0;                    // 0 = now

string D(datetime t) { return TimeToString(t, TIME_DATE); }                       // 2026.10.20
string Stamp(datetime t) { MqlDateTime m; TimeToStruct(t, m); return StringFormat("%04d%02d%02d%02d%02d", m.year, m.mon, m.day, m.hour, m.min); }

bool ExportBars(ENUM_TIMEFRAMES tf, string name, datetime from, datetime to)
{
   MqlRates r[];
   int n = CopyRates(InpSymbol, tf, from, to, r);
   if (n <= 0) { PrintFormat("[FAIL] %s bars: %d (err %d) - open a %s chart once so MT5 loads the history, then run again", name, n, GetLastError(), name); return false; }
   string fn = StringFormat("%s_%s_%s_%s.csv", InpSymbol, name, Stamp(r[0].time), Stamp(r[n - 1].time));
   int h = FileOpen(fn, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h == INVALID_HANDLE) { PrintFormat("[FAIL] open %s err %d", fn, GetLastError()); return false; }
   int dg = (int)SymbolInfoInteger(InpSymbol, SYMBOL_DIGITS);
   FileWriteString(h, "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\r\n");
   for (int i = 0; i < n; i++)
      FileWriteString(h, StringFormat("%s\t%s\t%s\t%s\t%s\t%s\t%I64d\t%I64d\t%d\r\n", D(r[i].time), TimeToString(r[i].time, TIME_SECONDS),
         DoubleToString(r[i].open, dg), DoubleToString(r[i].high, dg), DoubleToString(r[i].low, dg), DoubleToString(r[i].close, dg),
         r[i].tick_volume, r[i].real_volume, r[i].spread));
   FileClose(h);
   PrintFormat("[OK] %s: %d bars -> Common\\Files\\%s", name, n, fn);
   return true;
}

void OnStart()
{
   if (!SymbolSelect(InpSymbol, true)) { PrintFormat("[FAIL] symbol %s not found (err %d)", InpSymbol, GetLastError()); return; }
   datetime to = InpTo > 0 ? InpTo : TimeCurrent();

   ExportBars(PERIOD_M1, "M1", InpFrom, to);
   ExportBars(PERIOD_M15, "M15", InpFrom, to);

   string fn = StringFormat("%s_ticks_%s_%s.csv", InpSymbol, Stamp(InpFrom), Stamp(to));
   int h = FileOpen(fn, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h == INVALID_HANDLE) { PrintFormat("[FAIL] open %s err %d", fn, GetLastError()); return; }
   FileWriteString(h, "<DATE>\t<TIME>\t<BID>\t<ASK>\t<LAST>\t<VOLUME>\t<FLAGS>\r\n");
   int dg = (int)SymbolInfoInteger(InpSymbol, SYMBOL_DIGITS);
   long total = 0;
   for (datetime day = InpFrom; day < to && !IsStopped(); day += 86400)
   {
      datetime nx = MathMin(day + 86400, to);
      MqlTick t[];
      int got = -1;
      for (int tries = 0; tries < 5 && got < 0; tries++)                // the first call may still be downloading the day from the server
      {
         ResetLastError();
         got = CopyTicksRange(InpSymbol, t, COPY_TICKS_ALL, (ulong)day * 1000, (ulong)nx * 1000 - 1);
         if (got < 0) Sleep(2000);
      }
      if (got < 0) { PrintFormat("[FAIL] ticks %s err %d - run the script again from this day", D(day), GetLastError()); break; }
      for (int i = 0; i < got; i++)
      {
         datetime s = (datetime)(t[i].time_msc / 1000);
         FileWriteString(h, StringFormat("%s\t%s.%03d\t%s\t%s\t\t\t%d\r\n", D(s), TimeToString(s, TIME_SECONDS), (int)(t[i].time_msc % 1000),
            DoubleToString(t[i].bid, dg), DoubleToString(t[i].ask, dg), t[i].flags));
      }
      total += got;
      if (got > 0) PrintFormat("[ticks] %s: %d", D(day), got);
   }
   FileClose(h);
   PrintFormat("[OK] ticks: %I64d -> Common\\Files\\%s", total, fn);
   Print("Done. The files are in File > Open Data Folder > ..\\..\\Common\\Files (or %APPDATA%\\MetaQuotes\\Terminal\\Common\\Files).");
}
