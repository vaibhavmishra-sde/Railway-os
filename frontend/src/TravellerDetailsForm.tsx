import { useState } from "react";
import { canAddTraveller, emptyTraveller, validateTravellers, type TravellerDraft } from "./travellerForm";

type Props = { open: boolean; onClose: () => void };

export function TravellerDetailsForm({ open, onClose }: Props) {
  const [travellers, setTravellers] = useState<TravellerDraft[]>([emptyTraveller()]);
  const [submitted, setSubmitted] = useState(false);
  if (!open) return null;
  const errors = validateTravellers(travellers);
  const update = (index: number, field: keyof TravellerDraft, value: string) => setTravellers((current) => current.map((traveller, row) => row === index ? { ...traveller, [field]: value } : traveller));
  return <dialog open className="modal" aria-labelledby="traveller-details-title">
    <button className="close" aria-label="Close traveller details" onClick={onClose}>×</button>
    <span className="panel-label">Traveller details</span><h2 id="traveller-details-title">Who is travelling?</h2>
    <form onSubmit={(event) => { event.preventDefault(); setSubmitted(true); }}>
      {travellers.map((traveller, index) => <fieldset key={index} className="traveller-row"><legend>Traveller {index + 1}</legend>
        <label>Full name<input required value={traveller.fullName} onChange={(event) => update(index, "fullName", event.target.value)} /></label>
        <label>Date of birth<input type="date" value={traveller.dateOfBirth} onChange={(event) => update(index, "dateOfBirth", event.target.value)} /></label>
        {submitted && errors[index] && <p className="error" role="alert">{errors[index]}</p>}
        {travellers.length > 1 && <button type="button" className="book-link" onClick={() => setTravellers((current) => current.filter((_, row) => row !== index))}>Remove traveller</button>}
      </fieldset>)}
      {canAddTraveller(travellers) && <button type="button" className="book-link" onClick={() => setTravellers((current) => [...current, emptyTraveller()])}>Add traveller</button>}
      <button className="primary" type="submit" disabled={submitted && errors.some(Boolean)}>Continue to seat selection</button>
    </form>
  </dialog>;
}
