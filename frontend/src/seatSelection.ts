export type Availability = Record<string, number>;

export const availableSeatClasses = (availability: Availability) =>
  Object.entries(availability)
    .filter(([, count]) => count > 0)
    .sort(([left], [right]) => left.localeCompare(right));

export const canSelectSeatClass = (availability: Availability, seatClass: string) =>
  (availability[seatClass] ?? 0) > 0;
