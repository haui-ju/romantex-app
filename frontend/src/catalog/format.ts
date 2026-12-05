const soles = new Intl.NumberFormat("es-PE", { style: "currency", currency: "PEN" });
const whole = new Intl.NumberFormat("es-PE");

export const formatPrice = (amount: number) => soles.format(amount);
export const formatNumber = (value: number) => whole.format(value);
