export type TravellerDraft = { fullName: string; dateOfBirth: string };

export const emptyTraveller = (): TravellerDraft => ({ fullName: "", dateOfBirth: "" });

export const validateTraveller = (traveller: TravellerDraft): string | null => {
  if (traveller.fullName.trim().length < 2) return "Enter the traveller's full name.";
  if (traveller.dateOfBirth && traveller.dateOfBirth > new Date().toISOString().slice(0, 10)) return "Date of birth cannot be in the future.";
  return null;
};

export const validateTravellers = (travellers: TravellerDraft[]) => travellers.map(validateTraveller);
export const canAddTraveller = (travellers: TravellerDraft[]) => travellers.length < 6;
