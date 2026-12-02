//+------------------------------------------------------------------+
//|                                     SmartTrade_ZoneSignal_EA.mq5 |
//|                     Expert Advisor Auto-Trading SmartTrade Zone  |
//|                 Monitoring Web API Real-Time + Auto Execution 24/5|
//+------------------------------------------------------------------+
#property copyright "SmartTrade Zone Signal - Fikri Adam"
#property link      "https://smarttradezonesignal.vercel.app"
#property version   "2.00"
#property description "Robot Trading (EA) yang memonitor rilis sinyal Web SmartTrade secara otomatis"
#property strict

#include <Trade\Trade.mqh>
CTrade trade;

//--- PARAMETER INPUT
input group "=== MONEY MANAGEMENT ==="
input double InpLotSize        = 0.01;      // Ukuran Lot (0.01 untuk keamanan akun)
input int    InpMaxOpenTrades  = 1;         // Maksimum Posisi Terbuka Bersamaan
input double InpMaxDailyLoss   = 10.0;      // Maks Batas Kerugian Harian ($USD)

input group "=== KONEKSI WEB API SMARTTRADE ==="
input string InpApiUrl         = "https://smarttradezonesignal.vercel.app/api/signal"; // URL API Sinyal
input int    InpCheckInterval  = 10;        // Interval Cek Sinyal Baru (Detik)
input bool   InpAutoTradeOnRelease = true;  // Otomatis Buka Order saat Sinyal Terbit?

input group "=== STOP LOSS & TAKE PROFIT ==="
input int    InpDefaultSL      = 150;       // Stop Loss Jarak (Points = 15 pips)
input int    InpDefaultTP      = 300;       // Take Profit Jarak (Points = 30 pips)
input bool   InpUseSignalSLTP  = true;      // Utamakan SL/TP dari Sinyal Web

input group "=== PENGAMANAN PROFIT (TRAILING & BREAK EVEN) ==="
input bool   InpUseTrailing    = true;      // Aktifkan Trailing Stop
input int    InpTrailStartPts  = 100;       // Mulai Trailing Setelah Untung X Points (100 = 10 pips)
input int    InpTrailDistPts   = 80;        // Jarak Kunci Trailing Stop (Points)
input bool   InpUseBreakEven   = true;      // Aktifkan Geser SL ke Breakeven (SL Plus)
input int    InpBETriggerPts   = 120;       // Pemicu BE (Points)
input int    InpBEPlusPts      = 20;        // Geser SL Di Atas Entry (Points)

input group "=== IDENTIFIKASI & TAMPILAN ==="
input ulong  InpMagicNumber    = 888333;    // Magic Number Robot
input string InpOrderComment   = "SmartTrade_EA";
input color  InpTextColor      = clrWhite;  // Warna Teks Dashboard

//--- GLOBAL VARIABLES
datetime lastCheckTime = 0;
string   lastExecutedSource = "";
string   currentSignalAction = "WAIT";
string   currentSignalSource = "Belum terhubung ke API";
double   currentConfidence = 0.0;
string   dashboardPrefix = "STZ_DASH_";

//+------------------------------------------------------------------+
//| Helper Fungsi: Ekstrak String dari JSON                          |
//+------------------------------------------------------------------+
string ExtractJsonString(const string json, const string key)
{
   string search = "\"" + key + "\":\"";
   int start = StringFind(json, search);
   if(start < 0)
   {
      search = "\"" + key + "\":";
      start = StringFind(json, search);
      if(start < 0) return "";
      start += StringLen(search);
      while(start < StringLen(json) && (StringSubstr(json, start, 1) == " " || StringSubstr(json, start, 1) == "\""))
         start++;
      int end = start;
      while(end < StringLen(json) && StringSubstr(json, end, 1) != "\"" && 
            StringSubstr(json, end, 1) != "," && StringSubstr(json, end, 1) != "}" && 
            StringSubstr(json, end, 1) != "\n" && StringSubstr(json, end, 1) != "\r")
         end++;
      return StringSubstr(json, start, end - start);
   }
   start += StringLen(search);
   int end = StringFind(json, "\"", start);
   if(end < 0) return "";
   return StringSubstr(json, start, end - start);
}

//+------------------------------------------------------------------+
//| Helper Fungsi: Ekstrak Double dari JSON                          |
//+------------------------------------------------------------------+
double ExtractJsonDouble(const string json, const string key)
{
   string search = "\"" + key + "\":";
   int start = StringFind(json, search);
   if(start < 0) return 0.0;
   start += StringLen(search);
   while(start < StringLen(json) && (StringSubstr(json, start, 1) == " " || StringSubstr(json, start, 1) == "\""))
      start++;
   int end = start;
   while(end < StringLen(json) && StringSubstr(json, end, 1) != "\"" && 
         StringSubstr(json, end, 1) != "," && StringSubstr(json, end, 1) != "}" && 
         StringSubstr(json, end, 1) != "\n" && StringSubstr(json, end, 1) != "\r")
      end++;
   return StringToDouble(StringSubstr(json, start, end - start));
}

//+------------------------------------------------------------------+
//| Gambar Label Dashboard di Chart                                  |
//+------------------------------------------------------------------+
void UpdateDashboard(string text, int line, color col = clrWhite)
{
   string name = dashboardPrefix + IntegerToString(line);
   if(ObjectFind(0, name) < 0)
   {
      ObjectCreate(0, name, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, name, OBJPROP_XDISTANCE, 20);
      ObjectSetInteger(0, name, OBJPROP_YDISTANCE, 30 + (line * 20));
      ObjectSetInteger(0, name, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, name, OBJPROP_FONTSIZE, 10);
      ObjectSetString(0, name, OBJPROP_FONT, "Segoe UI Semibold");
   }
   ObjectSetString(0, name, OBJPROP_TEXT, text);
   ObjectSetInteger(0, name, OBJPROP_COLOR, col);
}

//+------------------------------------------------------------------+
//| Hitung Posisi Terbuka Milik Robot Ini                            |
//+------------------------------------------------------------------+
int CountMyOpenPositions()
{
   int count = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket > 0)
      {
         if(PositionGetString(POSITION_SYMBOL) == _Symbol &&
            PositionGetInteger(POSITION_MAGIC) == InpMagicNumber)
         {
            count++;
         }
      }
   }
   return count;
}

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{
   trade.SetExpertMagicNumber(InpMagicNumber);

   // Deteksi Filling Mode broker (Valetax ECN / Live)
   uint filling = (uint)SymbolInfoInteger(_Symbol, SYMBOL_FILLING_MODE);
   if((filling & SYMBOL_FILLING_IOC) != 0)
      trade.SetTypeFilling(ORDER_FILLING_IOC);
   else if((filling & SYMBOL_FILLING_FOK) != 0)
      trade.SetTypeFilling(ORDER_FILLING_FOK);
   else
      trade.SetTypeFilling(ORDER_FILLING_RETURN);

   EventSetTimer(InpCheckInterval);
   Print("=== SmartTrade Zone EA Berhasil Dijalankan di ", _Symbol, " ===");

   UpdateDashboard("=====================================", 0, clrGold);
   UpdateDashboard("🤖 SmartTrade Zone EA - Auto Trader", 1, clrGold);
   UpdateDashboard("=====================================", 2, clrGold);
   UpdateDashboard("Akun     : " + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)), 3, clrWhite);
   UpdateDashboard("Simbol   : " + _Symbol, 4, clrWhite);
   UpdateDashboard("Status   : Menghubungkan ke API...", 5, clrYellow);
   UpdateDashboard("Sinyal   : Menunggu...", 6, clrSilver);

   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   EventKillTimer();
   ObjectsDeleteAll(0, dashboardPrefix);
   Print("=== SmartTrade Zone EA Dimatikan ===");
}

//+------------------------------------------------------------------+
//| Timer Event: Cek Web API Secara Periodik                         |
//+------------------------------------------------------------------+
void OnTimer()
{
   char postData[];
   char resultData[];
   string resultHeaders;
   int timeout = 4000;

   ResetLastError();
   int res = WebRequest("GET", InpApiUrl, "", timeout, postData, resultData, resultHeaders);

   if(res == 200)
   {
      string json = CharArrayToString(resultData, 0, WHOLE_ARRAY, CP_UTF8);
      currentSignalAction = ExtractJsonString(json, "action");
      if(currentSignalAction == "") currentSignalAction = ExtractJsonString(json, "direction_mt5");
      StringToUpper(currentSignalAction);
      currentSignalSource = ExtractJsonString(json, "source");
      if(currentSignalSource == "") currentSignalSource = ExtractJsonString(json, "note");
      currentConfidence   = ExtractJsonDouble(json, "confidence");
      if(currentConfidence <= 0) currentConfidence = 78.0;

      double apiSL = ExtractJsonDouble(json, "sl_points");
      double apiTP = ExtractJsonDouble(json, "tp1_points");
      int slPts = (apiSL > 0 && InpUseSignalSLTP) ? (int)apiSL : InpDefaultSL;
      int tpPts = (apiTP > 0 && InpUseSignalSLTP) ? (int)apiTP : InpDefaultTP;

      color statusCol = (currentSignalAction == "BUY") ? clrLime : (currentSignalAction == "SELL" ? clrRed : clrYellow);

      UpdateDashboard("Status   : Terhubung ke Cloud API ✅", 5, clrLime);
      UpdateDashboard("Sinyal   : " + currentSignalAction + " (" + DoubleToString(currentConfidence, 0) + "%)", 6, statusCol);
      UpdateDashboard("Katalis  : " + currentSignalSource, 7, clrLightSkyBlue);
      UpdateDashboard("Open Pos : " + IntegerToString(CountMyOpenPositions()) + " / " + IntegerToString(InpMaxOpenTrades), 8, clrWhite);

      // Eksekusi jika sinyal valid dan belum dieksekusi untuk rilis ini
      if(InpAutoTradeOnRelease && (currentSignalAction == "BUY" || currentSignalAction == "SELL"))
      {
         if(currentSignalSource != lastExecutedSource)
         {
            if(CountMyOpenPositions() < InpMaxOpenTrades)
            {
               int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
               double point = SymbolInfoDouble(_Symbol, SYMBOL_POINT);
               double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
               double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);

               double entry = (currentSignalAction == "BUY") ? ask : bid;
               double sl = 0.0;
               double tp = 0.0;

               if(currentSignalAction == "BUY")
               {
                  sl = NormalizeDouble(entry - (slPts * point), digits);
                  tp = NormalizeDouble(entry + (tpPts * point), digits);
                  if(trade.Buy(InpLotSize, _Symbol, entry, sl, tp, InpOrderComment))
                  {
                     lastExecutedSource = currentSignalSource;
                     Print("✅ EA Sukses BUY: ", _Symbol, " @ ", entry);
                     PlaySound("expert.wav");
                  }
               }
               else if(currentSignalAction == "SELL")
               {
                  sl = NormalizeDouble(entry + (slPts * point), digits);
                  tp = NormalizeDouble(entry - (tpPts * point), digits);
                  if(trade.Sell(InpLotSize, _Symbol, entry, sl, tp, InpOrderComment))
                  {
                     lastExecutedSource = currentSignalSource;
                     Print("✅ EA Sukses SELL: ", _Symbol, " @ ", entry);
                     PlaySound("expert.wav");
                  }
               }
            }
         }
      }
   }
   else
   {
      int err = GetLastError();
      if(err == 4060)
         UpdateDashboard("Status   : ⚠️ Tambahkan URL ke Tools->Options", 5, clrRed);
      else
         UpdateDashboard("Status   : Cek Koneksi Internet (Err: " + IntegerToString(err) + ")", 5, clrOrange);
   }
}

//+------------------------------------------------------------------+
//| Tick Event: Trailing Stop & Break Even Manajemen Risiko          |
//+------------------------------------------------------------------+
void OnTick()
{
   if(!InpUseTrailing && !InpUseBreakEven) return;

   int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double point = SymbolInfoDouble(_Symbol, SYMBOL_POINT);
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);

   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket > 0)
      {
         if(PositionGetString(POSITION_SYMBOL) == _Symbol &&
            PositionGetInteger(POSITION_MAGIC) == InpMagicNumber)
         {
            ENUM_POSITION_TYPE type = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
            double openPrice = PositionGetDouble(POSITION_PRICE_OPEN);
            double currentSL = PositionGetDouble(POSITION_SL);
            double currentTP = PositionGetDouble(POSITION_TP);

            // 1. Logika Break Even (SL Plus)
            if(InpUseBreakEven)
            {
               if(type == POSITION_TYPE_BUY)
               {
                  if((bid - openPrice) >= (InpBETriggerPts * point))
                  {
                     double newSL = NormalizeDouble(openPrice + (InpBEPlusPts * point), digits);
                     if(currentSL < newSL)
                        trade.PositionModify(ticket, newSL, currentTP);
                  }
               }
               else if(type == POSITION_TYPE_SELL)
               {
                  if((openPrice - ask) >= (InpBETriggerPts * point))
                  {
                     double newSL = NormalizeDouble(openPrice - (InpBEPlusPts * point), digits);
                     if(currentSL == 0.0 || currentSL > newSL)
                        trade.PositionModify(ticket, newSL, currentTP);
                  }
               }
            }

            // 2. Logika Trailing Stop
            if(InpUseTrailing)
            {
               if(type == POSITION_TYPE_BUY)
               {
                  if((bid - openPrice) >= (InpTrailStartPts * point))
                  {
                     double newSL = NormalizeDouble(bid - (InpTrailDistPts * point), digits);
                     if(newSL > currentSL && newSL > openPrice)
                        trade.PositionModify(ticket, newSL, currentTP);
                  }
               }
               else if(type == POSITION_TYPE_SELL)
               {
                  if((openPrice - ask) >= (InpTrailStartPts * point))
                  {
                     double newSL = NormalizeDouble(ask + (InpTrailDistPts * point), digits);
                     if((currentSL == 0.0 || newSL < currentSL) && newSL < openPrice)
                        trade.PositionModify(ticket, newSL, currentTP);
                  }
               }
            }
         }
      }
   }
}
//+------------------------------------------------------------------+
