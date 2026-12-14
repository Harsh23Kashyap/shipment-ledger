// Retrospective fixed-action replay. This does not rerun a feedback policy.
export function replay(world, orders) {
  if (orders.length !== world.demand.length) throw Error('Order count mismatch');
  let onHand = 0, profit = 0, sold = 0;
  const schedule = new Map(), rows = [];
  for (let t = 0; t < orders.length; t++) {
    const q = orders[t];
    if (!Number.isSafeInteger(q) || q < 0 || q > 1000000000) throw Error('Invalid order quantity');
    const lead = world.lead[t];
    if (lead >= 0) schedule.set(t + lead, (schedule.get(t + lead) || 0) + q);
    const arrivals = schedule.get(t) || 0;
    schedule.delete(t);
    const sales = Math.min(onHand + arrivals, world.demand[t]);
    onHand += arrivals - sales;
    const reward = world.p * sales - world.h * onHand;
    profit += reward;
    sold += sales;
    rows.push({period: t + 1, order: q, arrivals, demand: world.demand[t], sales, ending: onHand, reward});
  }
  const demand = world.demand.reduce((a, b) => a + b, 0), ratio = profit / (world.p * demand);
  return {profit, unclipped_ratio: ratio, normalized_reward: Math.max(0, ratio), service: sold / demand, rows, scope: 'Retrospective single-action change with all later saved orders fixed; not an adaptive policy rerun or a new scientific finding.'};
}
