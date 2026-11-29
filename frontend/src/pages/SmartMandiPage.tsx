
import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { TrendingUp, Truck, Calculator, Trophy } from 'lucide-react';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { StateSelector } from '../components/selectors/StateSelector';
import { DistrictSelector } from '../components/selectors/DistrictSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';

export const SmartMandiPage: React.FC = () => {
  const [commodity, setCommodity] = useState('');
  const [stateFilter, setStateFilter] = useState('all');
  const [districtFilter, setDistrictFilter] = useState('all');
  const [quantity, setQuantity] = useState(100);
  const [transportCost, setTransportCost] = useState(500);

  const statesQuery = useQuery({
    queryKey: ['states'],
    queryFn: ({ signal }) => marketService.getStates(signal),
  });

  const districtsQuery = useQuery({
    queryKey: ['districts', stateFilter],
    queryFn: ({ signal }) => marketService.getDistricts(stateFilter, signal),
  });

  const commoditiesQuery = useQuery({
    queryKey: ['commodities', stateFilter],
    queryFn: ({ signal }) =>
      commodityService.getCommodities(undefined, stateFilter, signal),
  });

  useEffect(() => {
    if (!commodity && commoditiesQuery.data?.data?.length) {
      setCommodity(commoditiesQuery.data.data[0].name);
    }
  }, [commoditiesQuery.data, commodity]);

  // Comparison runs only when the user clicks the button
  const compareQuery = useQuery({
    queryKey: ['smart-mandi', commodity, stateFilter, districtFilter],
    queryFn: ({ signal }) =>
      priceService.compareMarketPrices(
        {
          commodity,
          state: stateFilter,
          district: districtFilter,
          variety: '',
          sort_by: 'modal_price',
          order: 'desc',
          page: 1,
          page_size: 25,
        },
        signal
      ),
    enabled: false,
  });

  const results = (compareQuery.data?.data ?? [])
    .filter((item) => Number.isFinite(item.modal_price))
    .map((item) => ({
      ...item,
      estimatedGross: item.modal_price * quantity,
      estimatedNet: item.modal_price * quantity - transportCost,
    }))
    .sort((a, b) => b.estimatedNet - a.estimatedNet);

  const bestMarket = results[0];

  const formatINR = (value: number) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(value);

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card">
        <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-800">
          <TrendingUp className="w-4 h-4" />
          Smart Market Intelligence
        </div>

        <h1 className="mt-2 text-2xl sm:text-3xl font-black text-forest-950">
          Smart Mandi Recommendation
        </h1>

        <p className="mt-2 text-sm text-slate-600 max-w-2xl">
          Estimate which mandi may provide the best return after your estimated transport expense.
        </p>
      </header>

      <section className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <CropSearch
            value={commodity}
            onChange={setCommodity}
            commodities={commoditiesQuery.data?.data ?? []}
          />

          <StateSelector
            states={statesQuery.data?.data ?? []}
            value={stateFilter}
            onChange={(value) => {
              setStateFilter(value);
              setDistrictFilter('all');
            }}
          />

          <DistrictSelector
            districts={districtsQuery.data?.data ?? []}
            value={districtFilter}
            onChange={setDistrictFilter}
          />

          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-bold uppercase tracking-wider text-emerald-900">
              Quantity (Quintals)
            </label>

            <input
              type="number"
              min="1"
              value={quantity}
              onChange={(e) =>
                setQuantity(Math.max(1, Number(e.target.value) || 1))
              }
              className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold"
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-bold uppercase tracking-wider text-emerald-900">
              Estimated Transport Cost (₹)
            </label>

            <input
              type="number"
              min="0"
              value={transportCost}
              onChange={(e) =>
                setTransportCost(Math.max(0, Number(e.target.value) || 0))
              }
              className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold"
            />
          </div>
        </div>
      </section>

      {/* COMPARE BUTTON */}
      <div className="flex justify-center">
        <button
          onClick={() => compareQuery.refetch()}
          disabled={!commodity || compareQuery.isFetching}
          className="w-full sm:w-auto rounded-2xl bg-emerald-700 px-8 py-4 font-bold text-white shadow-lg transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {compareQuery.isFetching
            ? 'Comparing Mandis...'
            : 'Compare Mandis'}
        </button>
      </div>

      {compareQuery.isFetching ? (
        <LoadingSkeleton count={4} variant="card" />
      ) : compareQuery.isError ? (
        <ErrorState
          message={compareQuery.error?.message}
          onRetry={() => compareQuery.refetch()}
        />
      ) : !compareQuery.data ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-slate-600">
          Select your crop and location, then click Compare Mandis.
        </div>
      ) : results.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-slate-600">
          No market data available for this selection.
        </div>
      ) : (
        <>
          {bestMarket && (
            <section className="rounded-3xl border border-emerald-200 bg-emerald-50 p-6 sm:p-8 shadow-farmer-card">
              <div className="flex items-center gap-2 text-emerald-800 font-bold">
                <Trophy className="w-5 h-5" />
                Best Estimated Return
              </div>

              <h2 className="mt-3 text-2xl font-black text-emerald-950">
                {bestMarket.market}, {bestMarket.district}
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-5">
                <div className="rounded-2xl bg-white p-4">
                  <p className="text-sm text-slate-600">Modal Price / Quintal</p>
                  <p className="mt-2 text-xl font-black text-emerald-900">
                    {formatINR(bestMarket.modal_price)}
                  </p>
                </div>

                <div className="rounded-2xl bg-white p-4">
                  <p className="text-sm text-slate-600">Estimated Gross</p>
                  <p className="mt-2 text-xl font-black text-slate-900">
                    {formatINR(bestMarket.estimatedGross)}
                  </p>
                </div>

                <div className="rounded-2xl bg-white p-4">
                  <p className="text-sm text-slate-600">
                    Estimated Net After Transport
                  </p>
                  <p className="mt-2 text-xl font-black text-emerald-800">
                    {formatINR(bestMarket.estimatedNet)}
                  </p>
                </div>
              </div>

              <p className="mt-4 text-sm text-emerald-900">
                Estimated transport expense: {formatINR(transportCost)}
              </p>
            </section>
          )}

          <section className="rounded-3xl border border-slate-200 bg-white shadow-farmer-card overflow-hidden">
            <div className="p-5 border-b border-slate-100">
              <h2 className="text-lg font-black text-forest-950">
                Mandi Return Comparison
              </h2>

              <p className="text-sm text-slate-500 mt-1">
                Sorted by estimated net return
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-forest-900 text-white">
                  <tr>
                    <th className="px-4 py-3">Rank</th>
                    <th className="px-4 py-3">Market</th>
                    <th className="px-4 py-3">District</th>
                    <th className="px-4 py-3 text-right">Modal / Qtl</th>
                    <th className="px-4 py-3 text-right">Gross Amount</th>
                    <th className="px-4 py-3 text-right">Transport</th>
                    <th className="px-4 py-3 text-right">Estimated Net</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">
                  {results.map((item, index) => (
                    <tr
                      key={`${item.market}-${item.observation_date}-${index}`}
                      className={
                        index === 0
                          ? 'bg-emerald-50'
                          : 'hover:bg-slate-50'
                      }
                    >
                      <td className="px-4 py-3 font-bold">{index + 1}</td>

                      <td className="px-4 py-3 font-bold">
                        {item.market}
                        {index === 0 && (
                          <span className="ml-2 text-xs text-emerald-700 font-bold">
                            BEST
                          </span>
                        )}
                      </td>

                      <td className="px-4 py-3">{item.district}</td>

                      <td className="px-4 py-3 text-right">
                        {formatINR(item.modal_price)}
                      </td>

                      <td className="px-4 py-3 text-right">
                        {formatINR(item.estimatedGross)}
                      </td>

                      <td className="px-4 py-3 text-right">
                        {formatINR(transportCost)}
                      </td>

                      <td className="px-4 py-3 text-right font-black text-emerald-800">
                        {formatINR(item.estimatedNet)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
            <Truck className="inline w-4 h-4 mr-2" />
            <Calculator className="inline w-4 h-4 mr-2" />
            This is an estimate based on modal market prices and the transport cost entered.
            It does not include labour, loading, unloading, commission, taxes or other expenses.
            Market prices may change. Confirm prices before travelling.
          </div>
        </>
      )}
    </div>
  );
};

export default SmartMandiPage;
