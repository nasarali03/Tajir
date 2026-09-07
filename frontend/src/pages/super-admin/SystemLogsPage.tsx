import { useMemo, useState } from "react";
import { Badge } from "@/components/ui-tajir/Badge";
import { Card } from "@/components/ui-tajir/Card";
import { Input } from "@/components/ui-tajir/Input";
import { Table, THead, TH, TBody, TR, TD } from "@/components/ui-tajir/Table";
import { LOGS, type SystemLog } from "@/mocks/tenants";
import { cn } from "@/lib/utils";

const FILTERS: Array<"All" | SystemLog["type"]> = ["All", "Auth", "Info", "Warning", "Error"];

function typeVariant(t: SystemLog["type"]) {
  return t === "Error" ? "danger" : t === "Warning" ? "warning" : t === "Auth" ? "purple" : "info";
}

export function SystemLogsPage() {
  const [type, setType] = useState<(typeof FILTERS)[number]>("All");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");

  const rows = useMemo(() => {
    return LOGS.filter((l) => {
      if (type !== "All" && l.type !== type) return false;
      const ts = new Date(l.timestamp).getTime();
      if (from && ts < new Date(from).getTime()) return false;
      if (to && ts > new Date(to).getTime() + 86400000) return false;
      return true;
    });
  }, [type, from, to]);

  return (
    <div className="space-y-5">
      <Card>
        <div className="flex flex-col md:flex-row md:items-end gap-3">
          <div className="flex gap-3">
            <div>
              <label className="block text-xs text-muted-foreground mb-1">From</label>
              <Input type="date" value={from} onChange={(e) => setFrom(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs text-muted-foreground mb-1">To</label>
              <Input type="date" value={to} onChange={(e) => setTo(e.target.value)} />
            </div>
          </div>
          <div className="flex flex-wrap gap-2 md:ml-auto">
            {FILTERS.map((f) => (
              <button
                key={f}
                onClick={() => setType(f)}
                className={cn(
                  "px-3 py-1.5 rounded-full text-sm font-medium border transition-colors",
                  type === f
                    ? "bg-brand text-brand-foreground border-brand"
                    : "bg-surface text-muted-foreground border-border hover:text-foreground",
                )}
              >
                {f}
              </button>
            ))}
          </div>
        </div>
      </Card>

      <Table>
        <THead>
          <tr>
            <TH>Timestamp</TH>
            <TH>Type</TH>
            <TH>User</TH>
            <TH>Action</TH>
            <TH>IP Address</TH>
            <TH className="text-right">Details</TH>
          </tr>
        </THead>
        <TBody>
          {rows.map((l) => (
            <TR key={l.id}>
              <TD className="text-muted-foreground">{new Date(l.timestamp).toLocaleString("en-GB")}</TD>
              <TD><Badge variant={typeVariant(l.type)}>{l.type}</Badge></TD>
              <TD>{l.user}</TD>
              <TD>{l.action}</TD>
              <TD className="text-muted-foreground font-mono text-xs">{l.ip}</TD>
              <TD className="text-right">
                <button className="text-sm text-brand hover:underline">View</button>
              </TD>
            </TR>
          ))}
        </TBody>
      </Table>
    </div>
  );
}
