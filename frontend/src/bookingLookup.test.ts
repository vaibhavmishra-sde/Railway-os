import { bookingLookupError, normalizePnr } from "./bookingLookup";

const assert = (condition: boolean, message: string) => { if (!condition) throw new Error(message); };
assert(normalizePnr(" ros00042ac ") === "ROS00042AC", "normalizes PNR input");
assert(bookingLookupError("ROS00042AC") === null, "accepts a valid PNR");
assert(bookingLookupError("bad pnr") !== null, "rejects spaces in PNR");
assert(bookingLookupError("123") !== null, "rejects short PNR");
