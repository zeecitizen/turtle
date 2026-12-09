//+------------------------------------------------------------------+
//| TurtleTickExport.mqh - the export shared by TurtleTickExportService (a service, always on) and TurtleTickExportOnce (a script
//| the updater starts when the terminal is not running). See TurtleTickExportService.mq5.
//+------------------------------------------------------------------+
input string InpSymbol = "XAUUSD";

const string REQ = "turtle_export_request.txt", STATUS = "turtle_export_status.txt";

void Status(string s)
{
   int h = FileOpen(STATUS, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h != INVALID_HANDLE) { FileWriteString(h, s); FileClose(h); }
}

string D(datetime t) { return TimeToString(t, TIME_DATE); }

int ExportBars(ENUM_TIMEFRAMES tf, string fn, datetime from, datetime to)
{
   MqlRates r[];
   int n = -1;
   for (int tries = 0; tries < 10 && n <= 0; tries++) { ResetLastError(); n = CopyRates(InpSymbol, tf, from, to, r); if (n <= 0) Sleep(1000); }
   if (n <= 0) return -1;
   int h = FileOpen(fn, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h == INVALID_HANDLE) return -1;
   int dg = (int)SymbolInfoInteger(InpSymbol, SYMBOL_DIGITS);
   FileWriteString(h, "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\r\n");
   for (int i = 0; i < n; i++)
      FileWriteString(h, StringFormat("%s\t%s\t%s\t%s\t%s\t%s\t%I64d\t%I64d\t%d\r\n", D(r[i].time), TimeToString(r[i].time, TIME_SECONDS),
         DoubleToString(r[i].open, dg), DoubleToString(r[i].high, dg), DoubleToString(r[i].low, dg), DoubleToString(r[i].close, dg),
         r[i].tick_volume, r[i].real_volume, r[i].spread));
   FileClose(h);
   return n;
}

void Export(datetime bars_from, datetime ticks_from)
{
   if (!SymbolSelect(InpSymbol, true)) { Status("error symbol " + InpSymbol + " not found"); return; }
   if (!TerminalInfoInteger(TERMINAL_CONNECTED)) { Status("error the Blueberry terminal is not connected (log in to an account first)"); return; }
   datetime to = TimeCurrent();
   Status("running M1 / M15 candles");
   int m1 = ExportBars(PERIOD_M1, "turtle_export_M1.csv", bars_from, to);
   int m15 = ExportBars(PERIOD_M15, "turtle_export_M15.csv", bars_from, to);
   if (m1 <= 0 || m15 <= 0) { Status(StringFormat("error no candles from %s (err %d)", TimeToString(bars_from), GetLastError())); return; }
   int h = FileOpen("turtle_export_ticks.csv", FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h == INVALID_HANDLE) { Status("error cannot write turtle_export_ticks.csv"); return; }
   FileWriteString(h, "<DATE>\t<TIME>\t<BID>\t<ASK>\t<LAST>\t<VOLUME>\t<FLAGS>\r\n");
   int dg = (int)SymbolInfoInteger(InpSymbol, SYMBOL_DIGITS);
   long total = 0;
   datetime d0 = ticks_from - ticks_from % 86400;
   for (datetime day = d0; day < to && !IsStopped(); day += 86400)
   {
      datetime nx = (datetime)MathMin(day + 86400, to + 1);
      Status(StringFormat("running ticks %s (%I64d so far)", D(day), total));
      MqlTick t[];
      int got = -1;
      for (int tries = 0; tries < 5 && got < 0; tries++)               // the first call may still be downloading the day
      {
         ResetLastError();
         got = CopyTicksRange(InpSymbol, t, COPY_TICKS_ALL, (ulong)day * 1000, (ulong)nx * 1000 - 1);
         if (got < 0) Sleep(2000);
      }
      if (got < 0) { FileClose(h); Status(StringFormat("error ticks %s (err %d)", D(day), GetLastError())); return; }
      for (int i = 0; i < got; i++)
      {
         if (t[i].time_msc < (long)ticks_from * 1000) continue;
         datetime s = (datetime)(t[i].time_msc / 1000);
         FileWriteString(h, StringFormat("%s\t%s.%03d\t%s\t%s\t\t\t%d\r\n", D(s), TimeToString(s, TIME_SECONDS), (int)(t[i].time_msc % 1000),
            DoubleToString(t[i].bid, dg), DoubleToString(t[i].ask, dg), t[i].flags));
         total++;
      }
   }
   FileClose(h);
   Status(StringFormat("done %I64d %d %d %s", total, m1, m15, TimeToString(to, TIME_DATE | TIME_SECONDS)));
}


// one request: read it, delete it, export. true = there was one
bool HandleRequest()
{
   if (!FileIsExist(REQ, FILE_COMMON)) return false;
   int h = FileOpen(REQ, FILE_READ | FILE_TXT | FILE_ANSI | FILE_COMMON);
   string line = h != INVALID_HANDLE ? FileReadString(h) : "";
   if (h != INVALID_HANDLE) FileClose(h);
   FileDelete(REQ, FILE_COMMON);
   string p[];
   if (StringSplit(line, ' ', p) < 2) { Status("error bad request '" + line + "'"); return true; }
   datetime bf = (datetime)StringToInteger(p[0]), tf = (datetime)StringToInteger(p[1]);
   PrintFormat("[TurtleTickExport] export: candles from %s, ticks from %s", TimeToString(bf), TimeToString(tf, TIME_DATE | TIME_SECONDS));
   Status("running connecting");
   for (int i = 0; i < 60 && !TerminalInfoInteger(TERMINAL_CONNECTED) && !IsStopped(); i++) Sleep(1000);   // just started: give it a minute to log in
   Export(bf, tf);
   return true;
}
