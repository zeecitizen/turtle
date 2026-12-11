//+------------------------------------------------------------------+
//| RileyIndexExport.mq5                                             |
//| One-shot SCRIPT (2026-12-11): 1-minute history of the Nasdaq-100 |
//| and S&P 500 index symbols for the Riley Coleman research         |
//| backtest (riley/rc_backtest.py). Finds the broker's names itself |
//| (NAS100 / US100 / USTEC / NDX ... and US500 / SPX500 / SP500).   |
//| Writes Common\Files\riley_<symbol>_M1.csv (server time, bid OHLC,|
//| spread in points) and riley_export_status.txt.                   |
//+------------------------------------------------------------------+
#property strict
#property version "1.00"

input datetime InpFrom = D'2023.01.01 00:00';

void Status(string s)
{
   int h = FileOpen("riley_export_status.txt", FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h != INVALID_HANDLE) { FileWriteString(h, s); FileClose(h); }
   Print(s);
}

bool IsIndex(string s, string &kind)
{
   string u = s; StringToUpper(u);
   string nq[] = {"NAS100", "US100", "USTEC", "NDX", "NASDAQ", "US_TECH", "USTECH", "NAS"};
   string es[] = {"US500", "SPX500", "SP500", "SPX", "USA500", "US_500", "S&P"};
   for (int i = 0; i < ArraySize(nq); i++) if (StringFind(u, nq[i]) == 0) { kind = "NQ"; return true; }
   for (int i = 0; i < ArraySize(es); i++) if (StringFind(u, es[i]) == 0) { kind = "ES"; return true; }
   return false;
}

int ExportSymbol(string sym)
{
   SymbolSelect(sym, true);
   string fn = "riley_" + sym + "_M1.csv";
   int h = FileOpen(fn, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if (h == INVALID_HANDLE) return -1;
   FileWriteString(h, "time,open,high,low,close,tickvol,spread\r\n");
   int dg = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   int total = 0;
   datetime from = InpFrom, now = TimeCurrent();
   while (from < now) {
      datetime to = from + 14 * 86400;
      MqlRates r[];
      int n = -1;
      for (int k = 0; k < 20 && n < 0; k++) { n = CopyRates(sym, PERIOD_M1, from, to - 60, r); if (n < 0) Sleep(500); }
      for (int i = 0; i < n; i++)
         FileWriteString(h, StringFormat("%I64d,%s,%s,%s,%s,%I64d,%d\r\n", (long)r[i].time, DoubleToString(r[i].open, dg), DoubleToString(r[i].high, dg),
                                         DoubleToString(r[i].low, dg), DoubleToString(r[i].close, dg), r[i].tick_volume, r[i].spread));
      if (n > 0) total += n;
      Status(StringFormat("running %s %s %d", sym, TimeToString(from, TIME_DATE), total));
      from = to;
   }
   FileClose(h);
   return total;
}

void OnStart()
{
   string out = "";
   int found = 0;
   for (int i = 0; i < SymbolsTotal(false); i++) {
      string s = SymbolName(i, false), kind;
      if (!IsIndex(s, kind)) continue;
      found++;
      int n = ExportSymbol(s);
      out += StringFormat("%s:%s:%d ", kind, s, n);
   }
   Status(found ? "done " + out : "error no Nasdaq / S&P index symbol found");
}
