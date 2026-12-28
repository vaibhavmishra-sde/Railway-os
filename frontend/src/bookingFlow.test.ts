import { bookingStepLabel, nextBookingStep } from "./bookingFlow";

const assert = (condition: boolean, message: string) => { if (!condition) throw new Error(message); };
assert(nextBookingStep("travellers", false) === "travellers", "does not advance an incomplete step");
assert(nextBookingStep("travellers", true) === "class", "advances to class selection");
assert(nextBookingStep("quote", true) === "success", "advances from quote to ticket");
assert(nextBookingStep("success", true) === "success", "keeps completed flow at success");
assert(bookingStepLabel("quote") === "Review quote", "labels the quote step");
