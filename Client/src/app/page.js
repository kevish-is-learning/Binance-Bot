"use client";
import { useState, useEffect } from 'react';

export default function Home() {
  const [symbol, setSymbol] = useState('BTCUSDT');
  const [price, setPrice] = useState(null);
  const [loadingPrice, setLoadingPrice] = useState(false);

  const [orderSide, setOrderSide] = useState('BUY');
  const [orderType, setOrderType] = useState('MARKET');
  const [quantity, setQuantity] = useState('0.001');
  const [orderPrice, setOrderPrice] = useState('');
  const [orderResult, setOrderResult] = useState('');
  const [orderLoading, setOrderLoading] = useState(false);

  const fetchPrice = async () => {
    setLoadingPrice(true);
    try {
      const res = await fetch(`/api/price?symbol=${symbol}`);
      const data = await res.json();
      if (data.price) {
        setPrice(data.price);
      } else {
        setPrice('Error/Not found');
      }
    } catch (e) {
      setPrice('Error fetching price');
    }
    setLoadingPrice(false);
  };

  useEffect(() => {
    fetchPrice();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [symbol]);

  const handleOrder = async (e) => {
    e.preventDefault();
    setOrderLoading(true);
    setOrderResult('');
    try {
      const res = await fetch('/api/order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symbol,
          side: orderSide,
          type: orderType,
          quantity,
          price: orderPrice
        })
      });
      const data = await res.json();
      setOrderResult(data.result || data.error);
    } catch (e) {
      setOrderResult(e.message);
    }
    setOrderLoading(false);
  };

  return (
    <div className="min-h-screen bg-[#09090b] text-white flex flex-col items-center py-12 px-4 font-sans selection:bg-fuchsia-500/30">
      
      {/* Background glow effects */}
      <div className="fixed top-[-10%] left-[-10%] w-96 h-96 bg-fuchsia-600/20 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="fixed bottom-[-10%] right-[-10%] w-96 h-96 bg-cyan-600/20 rounded-full blur-[120px] pointer-events-none"></div>

      <div className="z-10 w-full max-w-4xl flex flex-col items-center">
        <h1 className="text-5xl md:text-7xl font-black mb-2 tracking-tighter text-transparent bg-clip-text bg-gradient-to-br from-fuchsia-400 via-purple-400 to-cyan-400 drop-shadow-sm pb-2">
          DGN.trade
        </h1>
        <p className="text-zinc-400 font-medium mb-12 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          Connected to Binance Testnet
        </p>

        <div className="w-full grid grid-cols-1 md:grid-cols-2 gap-6">
          
          {/* Price Card */}
          <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-[2rem] p-8 shadow-2xl flex flex-col">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-zinc-200 tracking-tight">Market Intel 📊</h2>
            </div>
            
            <div className="flex space-x-3 mb-8">
              <input 
                className="bg-black/40 border border-white/10 text-white rounded-2xl px-5 py-3 w-full focus:outline-none focus:ring-2 focus:ring-fuchsia-500/50 transition-all text-lg font-bold uppercase"
                value={symbol}
                onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                placeholder="Ex: BTCUSDT"
              />
              <button 
                onClick={fetchPrice}
                className="bg-white/10 hover:bg-white/20 border border-white/10 text-white px-5 py-3 rounded-2xl font-bold transition-all active:scale-95"
              >
                🔄
              </button>
            </div>
            
            <div className="flex-1 flex flex-col justify-center items-center py-6 bg-black/20 rounded-[1.5rem] border border-white/5">
              <p className="text-zinc-500 text-sm font-bold uppercase tracking-widest mb-2">Live Price</p>
              <div className="text-4xl md:text-5xl font-black font-mono tracking-tighter text-emerald-400 drop-shadow-[0_0_15px_rgba(52,211,153,0.3)]">
                {loadingPrice ? 'FETCHING...' : (price ? `$${price}` : '--')}
              </div>
            </div>
          </div>

          {/* Order Card */}
          <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-[2rem] p-8 shadow-2xl relative overflow-hidden">
            
            <h2 className="text-xl font-bold text-zinc-200 tracking-tight mb-6">Execute Trade ⚡️</h2>
            
            <form className="space-y-5 relative z-10" onSubmit={handleOrder}>
              
              <div className="bg-black/20 p-2 rounded-2xl flex border border-white/5">
                 <button 
                    type="button"
                    className={`flex-1 py-3 rounded-xl font-bold text-sm transition-all ${orderSide === 'BUY' ? 'bg-emerald-500 text-black shadow-[0_0_20px_rgba(16,185,129,0.4)] scale-100' : 'text-zinc-400 hover:text-white'}`}
                    onClick={() => setOrderSide('BUY')}
                 >
                    LONG / BUY
                 </button>
                 <button 
                    type="button"
                    className={`flex-1 py-3 rounded-xl font-bold text-sm transition-all ${orderSide === 'SELL' ? 'bg-rose-500 text-white shadow-[0_0_20px_rgba(244,63,94,0.4)] scale-100' : 'text-zinc-400 hover:text-white'}`}
                    onClick={() => setOrderSide('SELL')}
                 >
                    SHORT / SELL
                 </button>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-zinc-500 mb-2 pl-1">Order Type</label>
                  <select 
                    className="w-full bg-black/40 border border-white/10 rounded-2xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500/50 appearance-none font-medium"
                    value={orderType} onChange={(e) => setOrderType(e.target.value)}
                  >
                    <option value="MARKET">🚀 MARKET</option>
                    <option value="LIMIT">🎯 LIMIT</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-zinc-500 mb-2 pl-1">Size</label>
                  <input 
                    type="number"
                    step="any"
                    required
                    placeholder="0.01"
                    className="w-full bg-black/40 border border-white/10 rounded-2xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500/50 font-mono"
                    value={quantity} onChange={(e) => setQuantity(e.target.value)}
                  />
                </div>
              </div>

              {orderType === 'LIMIT' && (
                <div className="animate-in fade-in slide-in-from-top-2 duration-300">
                  <label className="block text-xs font-bold uppercase tracking-wider text-zinc-500 mb-2 pl-1">Limit Price</label>
                  <input 
                    type="number"
                    step="any"
                    placeholder="Target price..."
                    className="w-full bg-black/40 border border-white/10 rounded-2xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-cyan-500/50 font-mono"
                    value={orderPrice} onChange={(e) => setOrderPrice(e.target.value)}
                  />
                </div>
              )}

              <button 
                type="submit" 
                disabled={orderLoading}
                className={`w-full mt-2 py-4 rounded-2xl font-black text-lg text-white transition-all transform hover:scale-[1.02] active:scale-[0.98] shadow-xl flex justify-center items-center gap-2
                ${orderSide === 'BUY' ? 'bg-gradient-to-r from-emerald-400 to-emerald-600 shadow-emerald-500/20' : 'bg-gradient-to-r from-rose-500 to-rose-700 shadow-rose-500/20'} 
                ${orderLoading ? 'opacity-70 blur-[1px] cursor-wait' : ''}`}
              >
                {orderLoading ? (
                   <span className="animate-pulse">PROCESSING...</span>
                ) : (
                   `Ape In ${symbol} `
                )}
              </button>
            </form>
          </div>

        </div>

        {/* Output Console */}
        {orderResult && (
           <div className="w-full mt-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
             <div className="bg-black/60 backdrop-blur-md border border-white/10 p-5 rounded-[1.5rem] relative">
               <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-fuchsia-500 to-cyan-500 opacity-50 rounded-t-xl"></div>
               <h3 className="text-xs font-bold uppercase text-zinc-500 mb-3 tracking-widest pl-1">Terminal Output</h3>
               <div className="font-mono text-sm text-cyan-300 whitespace-pre-wrap leading-relaxed overflow-auto max-h-60">
                 {orderResult}
               </div>
             </div>
           </div>
        )}
        
      </div>
    </div>
  );
}
