//+------------------------------------------------------------------+
//|                                        AutoEntry_SmartTrade.mq5  |
//|                 Skrip Auto Entry Otomatis SmartTrade Zone Signal |
//|                     Integrasi Web API & Eksekusi Cepat Akun Live |
//+------------------------------------------------------------------+
#property copyright "SmartTrade Zone Signal - Fikri Adam"
#property link      "https://smarttradezonesignal.vercel.app"
#property version   "1.00"
#property description "Skrip Auto-Entry pintar yang membaca sinyal web SmartTrade Zone & eksekusi instan"
#property script
#property show_inputs

#include <Trade\Trade.mqh>
CTrade trade;

//--- ENUM MODE OPERASI
enum ENUM_SIGNAL_MODE
{
   MODE_AUTO_WEB_API = 0,    // Ambil Otomatis dari Web API SmartTrade
   MODE_MANUAL_BUY   = 1,    // Paksa Eksekusi BUY Instan (Sesuai SL/TP)
   MODE_MANUAL_SELL  = 2     // Paksa Eksekusi SELL Instan (Sesuai SL/TP)
};

//--- PARAMETER INPUT
input group "=== PENGATURAN SUMBER SINYAL ==="
input ENUM_SIGNAL_MODE InpSignalMode = MODE_AUTO_WEB_API; // Mode Sinyal Entry
input string InpApiUrl = "https://smarttradezonesignal.vercel.app/api/signal"; // URL API Sinyal
input bool   InpConfirmPrompt = true;                     // Tampilkan Kotak Dialog Konfirmasi?

input group "=== MONEY & RISK MANAGEMENT ==="
input double InpLotSize       = 0.01;                     // Ukuran Lot (Wajib 0.01 untuk Akun Aman)
input int    InpMaxSlippage   = 30;                       // Maksimum Toleransi Slippage (Points)
input int    InpDefaultSL     = 150;                      // Default Stop Loss (Points = 15 pips)
input int    InpDefaultTP     = 300;                      // Default Take Profit (Points = 30 pips)
input bool   InpUseSignalSLTP = true;                     // Pakai Jarak SL/TP dari Sinyal Web?

input group "=== IDENTIFIKASI ORDER ==="
input ulong  InpMagicNumber   = 888222;                   // Magic Number Order
input string InpOrderComment  = "SmartTrade_Auto";        // Komentar Tiket Order

//+------------------------------------------------------------------+
//| Helper Fungsi: Ekstrak String dari JSON Sederhana                |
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
//| Helper Fungsi: Ekstrak Nilai Numerik dari JSON Sederhana         |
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
   string valStr = StringSubstr(json, start, end - start);
   return StringToDouble(valStr);
}

//+------------------------------------------------------------------+
//| Skrip Entry Point                                                |
//+------------------------------------------------------------------+
void OnStart()
{
   Print("=================================================");
   Print("=== Memulai Skrip Auto-Entry SmartTrade Zone ===");
   Print("=================================================");

   string sym = _Symbol; // Gunakan simbol chart yang sedang aktif (misal XAUUSD.vx)
   if(!SymbolSelect(sym, true))
   {
      MessageBox("Gagal memilih simbol aktif: " + sym, "SmartTrade Error", MB_OK | MB_ICONERROR);
      return;
   }

   int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   double point = SymbolInfoDouble(sym, SYMBOL_POINT);
   double bid = SymbolInfoDouble(sym, SYMBOL_BID);
   double ask = SymbolInfoDouble(sym, SYMBOL_ASK);

   if(bid <= 0.0 || ask <= 0.0)
   {
      MessageBox("Harga bid/ask untuk " + sym + " tidak valid. Pastikan koneksi server broker aktif.", "Error Broker", MB_OK | MB_ICONERROR);
      return;
   }

   // Set Filling Mode Broker yang kompatibel (Valetax / ECN / Standard)
   uint filling = (uint)SymbolInfoInteger(sym, SYMBOL_FILLING_MODE);
   if((filling & SYMBOL_FILLING_IOC) != 0)
      trade.SetTypeFilling(ORDER_FILLING_IOC);
   else if((filling & SYMBOL_FILLING_FOK) != 0)
      trade.SetTypeFilling(ORDER_FILLING_FOK);
   else
      trade.SetTypeFilling(ORDER_FILLING_RETURN);

   trade.SetExpertMagicNumber(InpMagicNumber);
   trade.SetDeviationInPoints(InpMaxSlippage);

   string action = "";
   string source = "";
   double confidence = 0.0;
   int slPoints = InpDefaultSL;
   int tpPoints = InpDefaultTP;

   // 1. Penentuan Sinyal
   if(InpSignalMode == MODE_MANUAL_BUY)
   {
      action = "BUY";
      source = "Manual Force Buy Trigger";
      confidence = 90.0;
   }
   else if(InpSignalMode == MODE_MANUAL_SELL)
   {
      action = "SELL";
      source = "Manual Force Sell Trigger";
      confidence = 90.0;
   }
   else
   {
      // Ambil sinyal dari Web API
      char postData[];
      char resultData[];
      string resultHeaders;
      int timeout = 5000;

      ResetLastError();
      int res = WebRequest("GET", InpApiUrl, "", timeout, postData, resultData, resultHeaders);

      if(res == -1)
      {
         int err = GetLastError();
         Print("WebRequest Error Code: ", err);

         // Jika WebRequest diblokir karena URL belum di-whitelist di MT5
         if(err == 4060 || err == 4014)
         {
            int choice = MessageBox(
               "⚠️ WebRequest Belum Diaktifkan di MT5!\n\n" +
               "Untuk membaca API otomatis:\n" +
               "1. Buka menu Tools -> Options (Ctrl+O)\n" +
               "2. Klik tab 'Expert Advisors'\n" +
               "3. Centang 'Allow WebRequest for listed URL'\n" +
               "4. Tambahkan: https://smarttradezonesignal.vercel.app\n\n" +
               "Apakah ingin menggunakan Sinyal Terverifikasi Terakhir (SELL Emas - Prelim GDP 4.3%)?",
               "Koneksi API MT5",
               MB_YESNO | MB_ICONQUESTION
            );

            if(choice == IDYES)
            {
               action = "SELL";
               source = "US Prelim GDP 4.3% > 3.5% (High Impact Rally USD)";
               confidence = 78.0;
               slPoints = 150;
               tpPoints = 300;
            }
            else
            {
               return;
            }
         }
         else
         {
            MessageBox("Gagal memanggil API Web (Error: " + IntegerToString(err) + "). Gunakan mode manual atau aktifkan internet.", "API Error", MB_OK | MB_ICONERROR);
            return;
         }
      }
      else
      {
         // Sukses membaca respon Web API
         string jsonResponse = CharArrayToString(resultData, 0, WHOLE_ARRAY, CP_UTF8);
         Print("Web API Response: ", jsonResponse);

         action = ExtractJsonString(jsonResponse, "action");
         if(action == "") action = ExtractJsonString(jsonResponse, "direction_mt5");
         StringToUpper(action);
         source = ExtractJsonString(jsonResponse, "source");
         if(source == "") source = ExtractJsonString(jsonResponse, "note");
         confidence = ExtractJsonDouble(jsonResponse, "confidence");
         if(confidence <= 0) confidence = 78.0;

         if(InpUseSignalSLTP)
         {
            double apiSL = ExtractJsonDouble(jsonResponse, "sl_points");
            double apiTP = ExtractJsonDouble(jsonResponse, "tp1_points");
            if(apiSL > 0) slPoints = (int)apiSL;
            if(apiTP > 0) tpPoints = (int)apiTP;
         }
      }
   }

   // 2. Validasi Sinyal
   if(action != "BUY" && action != "SELL")
   {
      MessageBox("Sinyal saat ini adalah: " + (action == "" ? "WAIT / NETRAL" : action) + "\nTidak ada order yang dieksekusi.", "SmartTrade Info", MB_OK | MB_ICONINFORMATION);
      return;
   }

   // 3. Kalkulasi Harga Eksekusi, SL, dan TP
   double entryPrice = 0.0;
   double slPrice = 0.0;
   double tpPrice = 0.0;

   if(action == "BUY")
   {
      entryPrice = ask;
      slPrice = NormalizeDouble(entryPrice - (slPoints * point), digits);
      tpPrice = NormalizeDouble(entryPrice + (tpPoints * point), digits);
   }
   else // SELL
   {
      entryPrice = bid;
      slPrice = NormalizeDouble(entryPrice + (slPoints * point), digits);
      tpPrice = NormalizeDouble(entryPrice - (tpPoints * point), digits);
   }

   // 4. Konfirmasi Dialog ke Trader (Jika Diaktifkan)
   if(InpConfirmPrompt)
   {
      string msg = "=== KONFIRMASI AUTO-ENTRY SMARTTRADE ZONE ===\n\n" +
                   "Simbol        : " + sym + "\n" +
                   "Aksi Order    : " + (action == "BUY" ? "🟢 BUY (LONG)" : "🔴 SELL (SHORT)") + "\n" +
                   "Sinyal Dari   : " + source + "\n" +
                   "Probabilitas  : " + DoubleToString(confidence, 0) + "%\n" +
                   "Ukuran Lot    : " + DoubleToString(InpLotSize, 2) + "\n" +
                   "Harga Entry   : " + DoubleToString(entryPrice, digits) + "\n" +
                   "Stop Loss     : " + DoubleToString(slPrice, digits) + " (" + IntegerToString(slPoints) + " pts)\n" +
                   "Take Profit   : " + DoubleToString(tpPrice, digits) + " (" + IntegerToString(tpPoints) + " pts)\n\n" +
                   "Apakah Anda yakin ingin mengeksekusi order ini sekarang?";

      int userResponse = MessageBox(msg, "Konfirmasi Auto-Entry MT5", MB_YESNO | (action == "BUY" ? MB_ICONQUESTION : MB_ICONEXCLAMATION));
      if(userResponse != IDYES)
      {
         Print("Auto-Entry dibatalkan oleh pengguna.");
         return;
      }
   }

   // 5. Eksekusi Order ke Server Broker
   bool success = false;
   if(action == "BUY")
   {
      success = trade.Buy(InpLotSize, sym, entryPrice, slPrice, tpPrice, InpOrderComment);
   }
   else
   {
      success = trade.Sell(InpLotSize, sym, entryPrice, slPrice, tpPrice, InpOrderComment);
   }

   // 6. Tanggapan Hasil Eksekusi
   if(success)
   {
      ulong ticket = trade.ResultOrder();
      string successMsg = "🎉 ORDER BERHASIL DIEKSEKUSI!\n\n" +
                          "Tiket Order   : #" + IntegerToString(ticket) + "\n" +
                          "Simbol        : " + sym + "\n" +
                          "Aksi          : " + action + "\n" +
                          "Lot           : " + DoubleToString(InpLotSize, 2) + "\n" +
                          "Harga Deal    : " + DoubleToString(trade.ResultPrice(), digits) + "\n" +
                          "Stop Loss     : " + DoubleToString(slPrice, digits) + "\n" +
                          "Take Profit   : " + DoubleToString(tpPrice, digits) + "\n\n" +
                          "Status        : Posisi terbuka di tab Perdagangan (Trade)";

      Print(successMsg);
      PlaySound("expert.wav");
      MessageBox(successMsg, "SmartTrade - Order Sukses", MB_OK | MB_ICONINFORMATION);
   }
   else
   {
      uint retcode = trade.ResultRetcode();
      string retDesc = trade.ResultRetcodeDescription();
      string errorMsg = "❌ ORDER GAGAL DIEKSEKUSI!\n\n" +
                        "Simbol    : " + sym + "\n" +
                        "Aksi      : " + action + "\n" +
                        "Error Code: " + IntegerToString(retcode) + "\n" +
                        "Penyebab  : " + retDesc + "\n\n" +
                        "Tips: Periksa apakah tombol 'Algo Trading' di toolbar MT5 sudah menyala hijau.";

      Print(errorMsg);
      PlaySound("timeout.wav");
      MessageBox(errorMsg, "SmartTrade - Order Gagal", MB_OK | MB_ICONERROR);
   }
}
//+------------------------------------------------------------------+
