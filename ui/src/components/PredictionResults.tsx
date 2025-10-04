import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { CheckCircle, XCircle, AlertTriangle, Download, ChevronDown, ChevronUp } from "lucide-react";
import type { PredictionResult } from "@/types/exoplanet";
import { useState } from "react";

interface PredictionResultsProps {
  result: PredictionResult;
  onDownload: () => void;
}

export const PredictionResults = ({ result, onDownload }: PredictionResultsProps) => {
  const [showDetails, setShowDetails] = useState(false);

  const getStatusConfig = (status: string) => {
    switch (status) {
      case 'CANDIDATE':
        return {
          color: 'hsl(var(--candidate))',
          bgColor: 'hsl(var(--candidate) / 0.1)',
          icon: <AlertTriangle className="w-5 h-5" />,
          label: 'Candidate'
        };
      case 'CONFIRMED':
        return {
          color: 'hsl(var(--confirmed))',
          bgColor: 'hsl(var(--confirmed) / 0.1)',
          icon: <CheckCircle className="w-5 h-5" />,
          label: 'Confirmed'
        };
      case 'FALSE POSITIVE':
        return {
          color: 'hsl(var(--false-positive))',
          bgColor: 'hsl(var(--false-positive) / 0.1)',
          icon: <XCircle className="w-5 h-5" />,
          label: 'False Positive'
        };
      case 'REFUTED':
        return {
          color: 'hsl(var(--refuted))',
          bgColor: 'hsl(var(--refuted) / 0.1)',
          icon: <XCircle className="w-5 h-5" />,
          label: 'Refuted'
        };
      default:
        return {
          color: 'hsl(var(--muted-foreground))',
          bgColor: 'hsl(var(--muted) / 0.1)',
          icon: <AlertTriangle className="w-5 h-5" />,
          label: status
        };
    }
  };

  const config = getStatusConfig(result.status);

  return (
    <Card className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Prediction Results</h2>
        <Button variant="outline" size="sm" onClick={onDownload}>
          <Download className="w-4 h-4 mr-2" />
          Download
        </Button>
      </div>

      {/* Status Badge */}
      <div 
        className="p-6 rounded-lg border-2"
        style={{ 
          borderColor: config.color,
          backgroundColor: config.bgColor 
        }}
      >
        <div className="flex items-center gap-3 mb-2">
          <div style={{ color: config.color }}>
            {config.icon}
          </div>
          <h3 className="text-2xl font-bold" style={{ color: config.color }}>
            {config.label}
          </h3>
        </div>
        <p className="text-sm text-muted-foreground">
          {new Date(result.timestamp).toLocaleString()}
        </p>
      </div>

      {/* Confidence Score */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium">Overall Confidence</span>
          <span className="text-2xl font-bold" style={{ color: config.color }}>
            {Math.round(result.confidence * 100)}%
          </span>
        </div>
        <Progress 
          value={result.confidence * 100} 
          className="h-3"
        />
      </div>

      {/* All Confidence Scores */}
      <div className="space-y-3">
        <h4 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
          Probability Distribution
        </h4>
        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <div className="flex justify-between text-sm">
              <span>Candidate</span>
              <span className="font-medium">{Math.round(result.confidenceScores.candidate * 100)}%</span>
            </div>
            <Progress value={result.confidenceScores.candidate * 100} className="h-2" />
          </div>
          <div className="space-y-1">
            <div className="flex justify-between text-sm">
              <span>Confirmed</span>
              <span className="font-medium">{Math.round(result.confidenceScores.confirmed * 100)}%</span>
            </div>
            <Progress value={result.confidenceScores.confirmed * 100} className="h-2" />
          </div>
          <div className="space-y-1">
            <div className="flex justify-between text-sm">
              <span>False Positive</span>
              <span className="font-medium">{Math.round(result.confidenceScores.falsePositive * 100)}%</span>
            </div>
            <Progress value={result.confidenceScores.falsePositive * 100} className="h-2" />
          </div>
          <div className="space-y-1">
            <div className="flex justify-between text-sm">
              <span>Refuted</span>
              <span className="font-medium">{Math.round(result.confidenceScores.refuted * 100)}%</span>
            </div>
            <Progress value={result.confidenceScores.refuted * 100} className="h-2" />
          </div>
        </div>
      </div>

      {/* Explanation */}
      <div>
        <h4 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3">
          Technical Explanation
        </h4>
        <p className="text-sm leading-relaxed bg-muted/30 p-4 rounded-lg">
          {result.explanation}
        </p>
      </div>

      {/* Key Features Toggle */}
      <div>
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="w-full flex items-center justify-between p-3 rounded-lg hover:bg-muted/50 transition-colors"
        >
          <h4 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
            Key Influencing Features
          </h4>
          {showDetails ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </button>

        {showDetails && (
          <div className="mt-3 space-y-3">
            {result.keyFeatures.map((feature, index) => (
              <div key={index} className="space-y-1">
                <div className="flex justify-between text-sm">
                  <span className="font-medium">{feature.name}</span>
                  <span className="text-muted-foreground">
                    Value: {feature.value.toFixed(4)}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <Progress 
                    value={feature.importance * 100} 
                    className="h-2 flex-1"
                  />
                  <span className="text-xs font-medium text-muted-foreground w-12 text-right">
                    {Math.round(feature.importance * 100)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </Card>
  );
};
