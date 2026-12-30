import Checker from "./checker";
import Marked from "./marked";

const SAMPLE = "EVRI: We missed you today. Pay the £1.45 redelivery fee within 24 hours: evri-parcel-uk.com/pay";
const at = (text: string) => ({ start: SAMPLE.indexOf(text), end: SAMPLE.indexOf(text) + text.length });

export default function Page() {
  return (
    <Checker>
      <section className="sample">
        <h2>What you get back</h2>
        <Marked
          message={SAMPLE}
          signals={[
            { id: "fee", title: "It asks for a small fee first", why: "The £1.45 isn't the point. The page is there to take your card number.", evidence: [at("Pay the £1.45 redelivery fee")] },
            { id: "rush", title: "It rushes you", why: "A real parcel doesn't vanish in 24 hours.", evidence: [at("within 24 hours")] },
            { id: "site", title: "It isn't Evri's website", why: "Theirs is evri.com. Anyone can register a longer name with “evri” in it.", evidence: [at("evri-parcel-uk.com/pay")] },
          ]}
        />
      </section>
    </Checker>
  );
}
