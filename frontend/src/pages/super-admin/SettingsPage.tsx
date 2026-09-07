import { Card, CardHeader } from "@/components/ui-tajir/Card";
import { Toggle } from "@/components/ui-tajir/Toggle";
import { Input } from "@/components/ui-tajir/Input";
import { Button } from "@/components/ui-tajir/Button";
import { useState } from "react";

export function SettingsPage() {
  const [whatsapp, setWhatsapp] = useState(true);
  const [maintenance, setMaintenance] = useState(false);

  return (
    <div className="max-w-3xl space-y-6">
      <Card>
        <CardHeader title="Platform" subtitle="Global Tajir settings that apply to all tenants." />
        <div className="space-y-5">
          <Input label="Platform name" defaultValue="Tajir" />
          <Input label="Support email" defaultValue="support@tajir.pk" />
        </div>
      </Card>

      <Card>
        <CardHeader title="Services" />
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">WhatsApp receipts</p>
              <p className="text-sm text-muted-foreground">Allow tenants to send bills over WhatsApp.</p>
            </div>
            <Toggle checked={whatsapp} onChange={setWhatsapp} />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Maintenance mode</p>
              <p className="text-sm text-muted-foreground">Pause tenant logins during deploys.</p>
            </div>
            <Toggle checked={maintenance} onChange={setMaintenance} />
          </div>
        </div>
        <div className="mt-6 flex justify-end">
          <Button>Save changes</Button>
        </div>
      </Card>
    </div>
  );
}
