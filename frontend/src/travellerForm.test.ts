import { canAddTraveller, emptyTraveller, validateTraveller, validateTravellers } from "./travellerForm";

export function runTravellerFormAssertions() {
  if (validateTraveller(emptyTraveller()) === null) throw new Error("Empty traveller was accepted");
  if (validateTraveller({ fullName: "Ada Lovelace", dateOfBirth: "1900-01-01" }) !== null) throw new Error("Valid traveller was rejected");
  if (validateTravellers([emptyTraveller(), { fullName: "Grace Hopper", dateOfBirth: "" }])[0] === null) throw new Error("Invalid row was not reported");
  if (!canAddTraveller([emptyTraveller()])) throw new Error("Traveller should be addable");
}
