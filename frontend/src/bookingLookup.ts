export const normalizePnr = (value: string) => value.trim().toUpperCase();

export const bookingLookupError = (value: string) =>
  /^[A-Z0-9]{6,12}$/.test(normalizePnr(value)) ? null : "Enter a valid PNR using 6–12 letters or numbers.";
