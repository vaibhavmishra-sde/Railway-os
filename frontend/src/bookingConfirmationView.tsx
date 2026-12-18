import { bookingQuote } from "./bookingConfirmation";
import { journeyTimeLabel } from "./serviceBoard";
import { journeyRouteLabel, journeySelectionLabel } from "./journeySelection";
import type { JourneySearchItem } from "./api";

type Props = {
  open: boolean;
  journey: JourneySearchItem;
  seatClass: string | null;
  origin: string;
  destination: string;
  error?: string | null;
  onClose: () => void;
  onConfirm: () => void;
};

export function BookingConfirmation({ open, journey, seatClass, origin, destination, error, onClose, onConfirm }: Props) {
  if (!open) return null;
  const quote = seatClass ? bookingQuote(seatClass, journey.fares, journey.available_seat_counts) : null;
  const confirmationError = error ?? (!quote || quote.remainingSeats === 0 ? "Select an available class to continue." : null);
  return <dialog open className="modal" aria-labelledby="confirmation-title">
    <button className="close" aria-label="Close booking confirmation" onClick={onClose}>×</button>
    <span className="panel-label">Quote review</span>
    <h2 id="confirmation-title">Confirm your journey</h2>
    {confirmationError ? <p className="error" role="alert">{confirmationError}</p> : <>
      <p><strong>{journeySelectionLabel(journey)}</strong></p>
      <p className="muted">{journeyRouteLabel(origin, destination)}</p>
      <p className="journey-preview">{journeyTimeLabel(journey.departure_time, journey.arrival_time)} · {journey.service_date}</p>
      <dl className="booking-summary"><div><dt>Class</dt><dd>{quote?.seatClass}</dd></div><div><dt>Fare</dt><dd>{quote?.fare == null ? "Contact operator" : `₹${quote.fare.toLocaleString("en-IN")}`}</dd></div><div><dt>Availability</dt><dd>{quote?.remainingSeats} seats remaining</dd></div></dl>
      <p className="muted">Payment is simulated for this prototype. Your seat is not held until confirmation.</p>
    </>}
    <button className="primary" onClick={confirmationError ? onClose : onConfirm}>{confirmationError ? "Return to class selection" : "Confirm (demo)"}</button>
  </dialog>;
}
