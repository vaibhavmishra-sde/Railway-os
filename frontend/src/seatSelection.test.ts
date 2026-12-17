import { availableSeatClasses, canSelectSeatClass } from "./seatSelection";

export function runSeatSelectionAssertions() {
  const availability = { FIRST_AC: 0, SLEEPER: 8, SECOND_AC: 2 };
  if (availableSeatClasses(availability).map(([seatClass]) => seatClass).join(",") !== "SECOND_AC,SLEEPER") {
    throw new Error("Unavailable classes were not filtered");
  }
  if (!canSelectSeatClass(availability, "SLEEPER") || canSelectSeatClass(availability, "FIRST_AC")) {
    throw new Error("Seat class selection rule is invalid");
  }
}
