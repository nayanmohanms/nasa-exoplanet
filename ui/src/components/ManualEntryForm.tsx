import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { InfoIcon } from "lucide-react";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import type { ExoplanetData } from "@/types/exoplanet";
import { CRITICAL_FIELDS, FIELD_DESCRIPTIONS } from "@/types/exoplanet";

interface ManualEntryFormProps {
  data: ExoplanetData;
  onChange: (data: ExoplanetData) => void;
  onPredict: () => void;
  isLoading: boolean;
}

export const ManualEntryForm = ({ data, onChange, onPredict, isLoading }: ManualEntryFormProps) => {
  const updateField = (field: keyof ExoplanetData, value: number | undefined) => {
    onChange({
      ...data,
      [field]: value,
    });
  };

  return (
    <Card className="p-6">
      <div className="mb-6">
        <h2 className="text-xl font-semibold">Quick Manual Entry</h2>
        <p className="text-sm text-muted-foreground mt-1">
          Enter only the most critical parameters for prediction
        </p>
      </div>
      
      <div className="space-y-6">
        {/* Planet-to-Star Radius Ratio */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <Label className="text-sm font-medium">
              Planet-to-Star Radius Ratio
            </Label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <InfoIcon className="w-4 h-4 text-muted-foreground cursor-help" />
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="text-sm">{FIELD_DESCRIPTIONS.pl_ratror}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <div className="space-y-2">
            <Slider
              value={[data.pl_ratror || 0]}
              onValueChange={([value]) => updateField('pl_ratror', value)}
              max={0.3}
              step={0.001}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>0</span>
              <span className="font-medium">{(data.pl_ratror || 0).toFixed(4)}</span>
              <span>0.3</span>
            </div>
          </div>
        </div>

        {/* Transit and RV Detection */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <Label className="text-sm font-medium">
              Detected by Both Transit & Radial Velocity
            </Label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <InfoIcon className="w-4 h-4 text-muted-foreground cursor-help" />
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="text-sm">{FIELD_DESCRIPTIONS.feat_tran_and_rv}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <div className="flex items-center gap-3">
            <Switch
              checked={data.feat_tran_and_rv === 1}
              onCheckedChange={(checked) => updateField('feat_tran_and_rv', checked ? 1 : 0)}
            />
            <span className="text-sm text-muted-foreground">
              {data.feat_tran_and_rv === 1 ? 'Yes - Both methods used' : 'No - Single method or none'}
            </span>
          </div>
        </div>

        {/* Semi-major Axis */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <Label className="text-sm font-medium">
              Semi-major Axis (AU)
            </Label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <InfoIcon className="w-4 h-4 text-muted-foreground cursor-help" />
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="text-sm">{FIELD_DESCRIPTIONS.pl_orbsmax}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <Input
            type="number"
            step="0.001"
            value={data.pl_orbsmax ?? ''}
            onChange={(e) => updateField('pl_orbsmax', e.target.value ? Number(e.target.value) : undefined)}
            placeholder="e.g., 1.0 (Earth's distance from Sun)"
            className="h-11"
          />
        </div>

        {/* Stellar Temperature */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <Label className="text-sm font-medium">
              Stellar Effective Temperature (K)
            </Label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <InfoIcon className="w-4 h-4 text-muted-foreground cursor-help" />
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="text-sm">{FIELD_DESCRIPTIONS.st_teff}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <Input
            type="number"
            step="1"
            value={data.st_teff ?? ''}
            onChange={(e) => updateField('st_teff', e.target.value ? Number(e.target.value) : undefined)}
            placeholder="e.g., 5778 (Sun's temperature)"
            className="h-11"
          />
        </div>

        {/* Planet Radius */}
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <Label className="text-sm font-medium">
              Planet Radius (Earth Radii)
            </Label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <InfoIcon className="w-4 h-4 text-muted-foreground cursor-help" />
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="text-sm">{FIELD_DESCRIPTIONS.pl_rade}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <div className="space-y-2">
            <Slider
              value={[data.pl_rade || 1]}
              onValueChange={([value]) => updateField('pl_rade', value)}
              min={0.1}
              max={20}
              step={0.1}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>0.1 (Small)</span>
              <span className="font-medium">{(data.pl_rade || 1).toFixed(2)} Earth radii</span>
              <span>20 (Large)</span>
            </div>
          </div>
        </div>
      </div>

      <Button 
        onClick={onPredict} 
        className="w-full mt-8 h-12 text-base font-semibold"
        size="lg"
        disabled={isLoading}
      >
        {isLoading ? "Analyzing System..." : "Run Prediction"}
      </Button>
      
      <p className="text-xs text-center text-muted-foreground mt-3">
        For more detailed analysis, upload a complete CSV file above
      </p>
    </Card>
  );
};
