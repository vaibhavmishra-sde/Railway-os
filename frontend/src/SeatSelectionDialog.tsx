import { useState } from "react";
import { availableSeatClasses, canSelectSeatClass, type Availability } from "./seatSelection";

type Props = {
  availability: Availability;
  open: boolean;
  onClose: () => void;
  onContinue: (seatClass: string) => void;
  error?: string | null;
};

export function SeatSelection({ availability, open, onClose, onContinue, error }: Props) {
  const classes = availableSeatClasses(availability);
  const [selected, setSelected] = useState(classes[0]?.[0] ?? "");
  if (!open) return null;
  return <dialog open className="modal" aria-labelledby="seat-selection-title">
    <button className="close" aria-label="Close seat selection" onClick={onClose}>×</button>
    <span className="panel-label">Class selection</span><h2 id="seat-selection-title">Choose your class</h2>
    {classes.length === 0 && <p className="error" role="alert">No seats are currently available.</p>}
    {error && <p className="error" role="alert" aria-live="polite">{error}</p>}
    <div role="radiogroup" aria-label="Available travel classes">
      {classes.map(([seatClass, count]) => <label key={seatClass} className="journey-meta"><input type="radio" name="seat-class" value={seatClass} checked={selected === seatClass} onChange={() => setSelected(seatClass)} />{seatClass} <small>{count} seats available</small></label>)}
    </div>
    <button className="primary" disabled={!canSelectSeatClass(availability, selected)} onClick={() => onContinue(selected)}>Review booking</button>
  </dialog>;
}
