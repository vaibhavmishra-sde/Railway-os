export type BookingQuote = {
  seatClass: string;
  fare: number | null;
  remainingSeats: number;
};

export const bookingQuote = (
  seatClass: string,
  fares: Record<string, number>,
  availability: Record<string, number>,
): BookingQuote => ({
  seatClass,
  fare: fares[seatClass] ?? null,
  remainingSeats: availability[seatClass] ?? 0,
});

export const selectionError = (seatClass: string, availability: Record<string, number>) =>
  seatClass && (availability[seatClass] ?? 0) > 0
    ? null
    : "That class is no longer available. Choose another class.";

export const demoPnr = (serviceId: number, seatClass: string) => {
  const classCode = seatClass.replace(/[^A-Z]/gi, "").slice(0, 2).toUpperCase().padEnd(2, "X");
  return `ROS${String(serviceId).padStart(5, "0")}${classCode}`;
};
