import type { JourneySearchItem } from "./api";
import { journeyRouteLabel, journeySelectionLabel } from "./journeySelection";
import { journeyTimeLabel } from "./serviceBoard";

type Props = {
  journey: JourneySearchItem;
  seatClass: string;
  pnr: string;
  origin: string;
  destination: string;
  onClose: () => void;
};

export function BookingSuccess({ journey, seatClass, pnr, origin, destination, onClose }: Props) {
  return <dialog open className="modal booking-success" aria-labelledby="booking-success-title">
    <span className="panel-label">Booking confirmed</span>
    <h2 id="booking-success-title">Your ticket is ready</h2>
    <p className="success-badge">Confirmed · PNR {pnr}</p>
    <section className="ticket-card" aria-label="Ticket details" tabIndex={0}>
      <strong>{journeySelectionLabel(journey)}</strong>
      <p className="muted">{journeyRouteLabel(origin, destination)}</p>
      <p>{journeyTimeLabel(journey.departure_time, journey.arrival_time)} · {journey.service_date}</p>
      <dl className="booking-summary"><div><dt>Class</dt><dd>{seatClass}</dd></div><div><dt>PNR</dt><dd>{pnr}</dd></div><div><dt>Status</dt><dd>Confirmed</dd></div></dl>
    </section>
    <p className="muted">Keep your PNR for booking lookup and travel support.</p>
    <div className="success-actions"><button className="primary" onClick={() => window.print()}>Print ticket</button><button className="secondary" onClick={onClose}>Back to journeys</button></div>
  </dialog>;
}
