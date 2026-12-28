export const BOOKING_STEPS = ["travellers", "class", "quote", "success"] as const;
export type BookingStep = (typeof BOOKING_STEPS)[number];

export const nextBookingStep = (step: BookingStep, ready: boolean): BookingStep => {
  if (!ready) return step;
  const index = BOOKING_STEPS.indexOf(step);
  return BOOKING_STEPS[Math.min(index + 1, BOOKING_STEPS.length - 1)];
};

export const bookingStepLabel = (step: BookingStep) => ({
  travellers: "Traveller details",
  class: "Seat class",
  quote: "Review quote",
  success: "Ticket ready",
}[step]);
