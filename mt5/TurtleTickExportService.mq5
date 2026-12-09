//+------------------------------------------------------------------+
//| TurtleTickExportService.mq5                                      |
//|                                                                  |
//| MT5 SERVICE for Turtle TV's "Update chart to latest ticks" button |
//| (Zee 2026-12-10). Install ONCE in the BLUEBERRY terminal:        |
//|   Navigator > Services > right-click TurtleTickExportService >   |
//|   Add service. It then starts with the terminal by itself.       |
//|                                                                  |
//| Waits for Common\Files\turtle_export_request.txt                 |
//|   "<bars from> <ticks from>"  (server-time seconds, as datetime) |
//| and writes, in MT5's own export format (as ExportBlueberryHistory)|
//|   turtle_export_M15.csv, turtle_export_M1.csv,                   |
//|   turtle_export_ticks.csv (one CopyTicksRange call per day)      |
//| reporting in turtle_export_status.txt:                           |
//|   "running <what>" / "done <ticks> <m1 bars> <m15 bars> <to>" /  |
//|   "error <why>".                                                 |
//+------------------------------------------------------------------+
#property service
#property strict
#property version "1.00"

#include "TurtleTickExport.mqh"

void OnStart()
{
   Print("[TurtleTickExport] waiting for requests from Turtle TV (Common Files: ", REQ, ")");
   while (!IsStopped()) { HandleRequest(); Sleep(1000); }
}
