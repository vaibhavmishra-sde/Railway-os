import { bookingQuote, demoPnr, selectionError } from "./bookingConfirmation";

const assert = (condition: boolean, message: string) => {
  if (!condition) throw new Error(message);
};

const quote = bookingQuote("AC", { AC: 1450 }, { AC: 12, SL: 0 });
assert(quote.fare === 1450 && quote.remainingSeats === 12, "builds an accurate booking quote");
assert(selectionError("AC", { AC: 12 }) === null, "accepts an available class");
assert(selectionError("SL", { SL: 0 }) !== null, "rejects an exhausted class");
assert(selectionError("", {}) !== null, "rejects an empty class");
assert(demoPnr(42, "AC") === "ROS00042AC", "creates a stable demo PNR");
