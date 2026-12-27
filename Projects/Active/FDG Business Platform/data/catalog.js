export const CATEGORIES = [
  { id: "all", label: "All businesses", lead: "Build a portfolio that grows at your pace." },
  { id: "fuel", label: "Fuel", lead: "See every liter, delivery, shift, and station decision." },
  { id: "food", label: "Food & beverage", lead: "Connect orders, kitchen flow, stock, production, and service." },
  { id: "retail", label: "Retail", lead: "Keep neighborhood selling simple while protecting stock and margin." },
  { id: "auto", label: "Automotive", lead: "Move vehicles through bays, fitment, inventory, and customer approval." },
  { id: "leisure", label: "Sports & leisure", lead: "Turn court availability into reliable bookings and member growth." },
  { id: "logistics", label: "Logistics", lead: "Coordinate fleet, dispatch, delivery evidence, and route exceptions." },
  { id: "mobility", label: "Mobility", lead: "Manage vehicle availability, trips, drivers, maintenance, and revenue." },
];

export const MODULES = [
  {
    id: "fuel",
    category: "fuel",
    name: "FDG Fuel Operations",
    shortName: "Fuel Operations",
    icon: "fuel",
    tone: "emerald",
    availability: "Working prototype",
    maturity: "Connected",
    description: "A fuel-native operating workspace for closeout, wet stock, deliveries, pricing, safety, and evidence.",
    outcome: "Record every liter. Close every shift with a record you can review.",
    billingModel: "Base + branch",
    plans: [
      { id: "station", name: "Station", basePrice: 250000, branchPrice: 90000, includedUsers: 5, features: ["Daily closeout", "Wet-stock control", "Evidence reports"] },
      { id: "network", name: "Network", basePrice: 480000, branchPrice: 65000, includedUsers: 12, features: ["Everything in Station", "Branch comparison", "Portfolio alerts"] },
    ],
  },
  {
    id: "micro-fuel",
    category: "fuel",
    name: "FDG Micro Fuel Station",
    shortName: "Micro Fuel Station",
    icon: "microFuel",
    tone: "lime",
    availability: "Prototype preview",
    maturity: "Setup flow",
    description: "A compact operating model for a smaller forecourt with simpler staffing and controlled growth.",
    outcome: "Start smaller without losing operating discipline.",
    billingModel: "Per location",
    plans: [{ id: "micro", name: "Micro", basePrice: 150000, branchPrice: 75000, includedUsers: 3, features: ["Shift closeout", "Tank records", "Owner view"] }],
  },
  {
    id: "restaurant",
    category: "food",
    name: "FDG Restaurant",
    shortName: "Restaurant",
    icon: "restaurant",
    tone: "amber",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "A domain-native restaurant workspace for tables, orders, kitchen flow, menu, stock, and service.",
    outcome: "Serve with clarity from order to kitchen to guest.",
    billingModel: "Base + branch",
    plans: [{ id: "service", name: "Service", basePrice: 220000, branchPrice: 85000, includedUsers: 6, features: ["Order flow", "Kitchen queue", "Menu and stock"] }],
  },
  {
    id: "neighborhood",
    category: "retail",
    name: "FDG Neighborhood Store",
    shortName: "Neighborhood Store",
    icon: "store",
    tone: "sky",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "Fast neighborhood selling, supplier restocking, customer credit, stock, and practical margin visibility.",
    outcome: "Simple selling. Better stock. Stronger neighborhood growth.",
    billingModel: "Per location",
    plans: [{ id: "store", name: "Store", basePrice: 95000, branchPrice: 60000, includedUsers: 3, features: ["Simple POS", "Stock movement", "Suki ledger"] }],
  },
  {
    id: "tire",
    category: "auto",
    name: "FDG Tire & Auto",
    shortName: "Tire & Auto",
    icon: "tire",
    tone: "slate",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "Service bays, work orders, fitment, technician progress, tire inventory, and customer status.",
    outcome: "Move every vehicle through the right work with less waiting.",
    billingModel: "Per branch",
    plans: [{ id: "shop", name: "Shop", basePrice: 190000, branchPrice: 95000, includedUsers: 5, features: ["Bay control", "Work orders", "Fitment inventory"] }],
  },
  {
    id: "pickleball",
    category: "leisure",
    name: "FDG Pickleball",
    shortName: "Pickleball",
    icon: "court",
    tone: "blue",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "Court availability, bookings, payments, occupancy, memberships, events, and reminders.",
    outcome: "Make every open court easier to discover and book.",
    billingModel: "Base + court",
    plans: [{ id: "club", name: "Club", basePrice: 120000, branchPrice: 35000, includedUsers: 4, features: ["Court schedule", "Booking flow", "Member view"] }],
  },
  {
    id: "logistics",
    category: "logistics",
    name: "FDG Logistics",
    shortName: "Logistics",
    icon: "truck",
    tone: "cyan",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "Fleet, dispatch, route state, delivery evidence, exceptions, maintenance, fuel, and profitability.",
    outcome: "Keep every delivery visible from dispatch to proof.",
    billingModel: "Base + vehicle",
    plans: [{ id: "fleet", name: "Fleet", basePrice: 280000, branchPrice: 45000, includedUsers: 8, features: ["Dispatch board", "Route state", "Proof of delivery"] }],
  },
  {
    id: "bakery",
    category: "food",
    name: "FDG Bakery",
    shortName: "Bakery",
    icon: "bakery",
    tone: "rose",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "Recipes, batches, central production, branch replenishment, freshness, waste, and demand.",
    outcome: "Bake to real demand and protect freshness across branches.",
    billingModel: "Base + branch",
    plans: [{ id: "batch", name: "Batch", basePrice: 160000, branchPrice: 70000, includedUsers: 5, features: ["Recipe control", "Batch status", "Freshness and waste"] }],
  },
  {
    id: "mobility",
    category: "mobility",
    name: "FDG Mobility",
    shortName: "Transport Rentals",
    icon: "car",
    tone: "violet",
    availability: "Roadmap",
    maturity: "Discovery only",
    description: "A shared family for bus, taxi, and car-rental availability, dispatch, trips, maintenance, and revenue.",
    outcome: "Put every vehicle, trip, and booking in the right operating context.",
    billingModel: "Per vehicle",
    plans: [{ id: "mobility", name: "Mobility", basePrice: 210000, branchPrice: 30000, includedUsers: 6, features: ["Availability", "Trip state", "Maintenance"] }],
  },
];

export const BASE_ROLES = ["Owner", "Administrator", "Manager", "Supervisor", "Staff", "Cashier", "Accountant", "Viewer"];

// Preserve prior illustrative quotes for already-created prototype subscriptions.
export const LEGACY_PLANS = Object.fromEntries(MODULES.flatMap(m => m.plans.map(p => [`${m.id}:${p.id}`, { ...p }])));
export const TRIAL_DAYS = 7;
for (const module of MODULES) {
  module.plans[0].basePrice = 50000;
  module.plans[0].branchPrice = 50000;
  module.billingModel = "Per module / branch · setup dependent";
}

export function getModule(id) {
  return MODULES.find((module) => module.id === id) ?? MODULES[0];
}

export function planTotal(plan, branches = 1) {
  return plan.basePrice + Math.max(0, Number(branches) - 1) * plan.branchPrice;
}

export function peso(centavos) {
  return new Intl.NumberFormat("en-PH", { style: "currency", currency: "PHP", maximumFractionDigits: 0 }).format(centavos / 100);
}
