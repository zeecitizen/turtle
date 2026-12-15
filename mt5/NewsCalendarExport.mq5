//+------------------------------------------------------------------+
//| NewsCalendarExport.mq5 - one-shot SCRIPT (2026-12-15)             |
//| Writes MT5's own economic calendar (the MetaQuotes calendar every |
//| terminal carries) to Common\Files\news_calendar.csv, so that EAs  |
//| can avoid news in the STRATEGY TESTER too (the calendar functions |
//| do not work inside the tester) and Python can study it.           |
//|                                                                   |
//| Zee 2026-12-15: two -$5,206 losses on 9 Dec (FOMC) and 10 Dec     |
//| (CPI) - "find out how we can avoid such loss on news".            |
//|                                                                   |
//| Times are the TRADE SERVER's clock (PXBT = UTC; Blueberry = UTC+2 |
//| or +3): column server_offset_s says how far that is from UTC, so  |
//| the file can be read correctly on any broker.                     |
//| Optionally also dumps M1 bars of InpBarsSymbol to                 |
//| Common\Files\<symbol>_M1_export.csv for the same window.          |
//+------------------------------------------------------------------+
#property script_show_inputs
#property version "1.00"

input datetime InpFrom       = D'2022.11.01';
input datetime InpTo         = D'2027.02.01';
input string   InpCurrencies = "USD";          // comma-separated currencies to keep
input int      InpMinImportance = 1;           // 1 low, 2 moderate, 3 high
input string   InpFile       = "news_calendar.csv";
input string   InpBarsSymbol = "";             // e.g. XAUUSDp: also export its M1 bars
input datetime InpBarsFrom   = D'2026.11.01';

string Imp(ENUM_CALENDAR_EVENT_IMPORTANCE i) { return i == CALENDAR_IMPORTANCE_HIGH ? "3" : i == CALENDAR_IMPORTANCE_MODERATE ? "2" : i == CALENDAR_IMPORTANCE_LOW ? "1" : "0"; }
string Val(long v) { return v == LONG_MIN ? "" : DoubleToString(v / 1000000.0, 4); }

void OnStart()
{
   long off = (long)(TimeTradeServer() - TimeGMT());
   off = (long)MathRound(off / 1800.0) * 1800;             // the server's offset from UTC, to the half hour
   int h = FileOpen(InpFile, FILE_WRITE | FILE_TXT | FILE_COMMON | FILE_ANSI);
   if (h == INVALID_HANDLE) { Print("[news] cannot write ", InpFile); return; }
   FileWriteString(h, "server_time,server_offset_s,currency,importance,time_mode,event_id,event_code,name,actual,forecast,previous\r\n");
   string cur[];
   int nc = StringSplit(InpCurrencies, ',', cur);
   int total = 0;
   for (int c = 0; c < nc; c++) {
      for (datetime a = InpFrom; a < InpTo; a += 31 * 86400) {             // month by month: one huge request can fail
         datetime b = MathMin(a + 31 * 86400, InpTo);
         MqlCalendarValue v[];
         int n = -1;
         for (int k = 0; k < 30 && n < 0; k++) { ResetLastError(); n = CalendarValueHistory(v, a, b, NULL, cur[c]); if (n < 0) Sleep(1000); }
         if (n < 0) { PrintFormat("[news] %s %s..%s failed, error %d", cur[c], TimeToString(a, TIME_DATE), TimeToString(b, TIME_DATE), GetLastError()); continue; }
         for (int i = 0; i < n; i++) {
            if (v[i].time < a || v[i].time >= b) continue;                   // month edges: each value once
            MqlCalendarEvent e;
            if (!CalendarEventById(v[i].event_id, e)) continue;
            if ((int)e.importance < InpMinImportance) continue;
            string name = e.name; StringReplace(name, ",", ";"); StringReplace(name, "\"", "'");
            FileWriteString(h, StringFormat("%s,%I64d,%s,%s,%d,%I64u,%s,%s,%s,%s,%s\r\n", TimeToString(v[i].time, TIME_DATE | TIME_MINUTES), off, cur[c],
                            Imp(e.importance), (int)e.time_mode, v[i].event_id, e.event_code, name, Val(v[i].actual_value), Val(v[i].forecast_value), Val(v[i].prev_value)));
            total++;
         }
      }
   }
   FileClose(h);
   PrintFormat("[news] %d events written to Common\\Files\\%s (server offset %I64d s)", total, InpFile, off);
   if (InpBarsSymbol != "") {
      SymbolSelect(InpBarsSymbol, true);
      MqlRates r[];
      int n = -1;
      for (int k = 0; k < 30 && n <= 0; k++) { n = CopyRates(InpBarsSymbol, PERIOD_M1, InpBarsFrom, TimeCurrent(), r); if (n <= 0) Sleep(1000); }
      int g = FileOpen(InpBarsSymbol + "_M1_export.csv", FILE_WRITE | FILE_TXT | FILE_COMMON | FILE_ANSI);
      FileWriteString(g, "server_time,open,high,low,close,tick_volume,spread\r\n");
      for (int i = 0; i < n; i++)
         FileWriteString(g, StringFormat("%s,%.2f,%.2f,%.2f,%.2f,%I64d,%d\r\n", TimeToString(r[i].time, TIME_DATE | TIME_MINUTES), r[i].open, r[i].high, r[i].low, r[i].close, r[i].tick_volume, r[i].spread));
      FileClose(g);
      PrintFormat("[news] %d M1 bars of %s written", n, InpBarsSymbol);
   }
   Print("[news] DONE");
}
