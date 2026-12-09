//+------------------------------------------------------------------+
//| TurtleTickExportOnce.mq5 - SCRIPT: answers one Turtle TV export request (Common\Files\turtle_export_request.txt) and ends.
//| Started by monitor/saad_view/update_chart.py through the terminal's /config start-up when the Blueberry terminal is not running.
//+------------------------------------------------------------------+
#property script_show_inputs
#property strict
#property version "1.00"
#include "TurtleTickExport.mqh"

void OnStart()
{
   if (!HandleRequest()) Status("error no request waiting");
}
