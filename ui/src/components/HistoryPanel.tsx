import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Clock, Trash2, Eye } from "lucide-react";
import type { PredictionResult } from "@/types/exoplanet";

interface HistoryPanelProps {
  history: PredictionResult[];
  onView: (result: PredictionResult) => void;
  onDelete: (id: string) => void;
}

export const HistoryPanel = ({ history, onView, onDelete }: HistoryPanelProps) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'CANDIDATE':
        return 'hsl(var(--candidate))';
      case 'CONFIRMED':
        return 'hsl(var(--confirmed))';
      case 'FALSE POSITIVE':
        return 'hsl(var(--false-positive))';
      case 'REFUTED':
        return 'hsl(var(--refuted))';
      default:
        return 'hsl(var(--muted-foreground))';
    }
  };

  if (history.length === 0) {
    return (
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Prediction History</h2>
        <div className="text-center py-8 text-muted-foreground">
          <Clock className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No predictions yet</p>
          <p className="text-sm mt-1">Your prediction history will appear here</p>
        </div>
      </Card>
    );
  }

  return (
    <Card className="p-6">
      <h2 className="text-xl font-semibold mb-4">Prediction History</h2>
      
      <div className="space-y-3">
        {history.map((result) => (
          <div
            key={result.id}
            className="p-4 border rounded-lg hover:bg-muted/30 transition-colors"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2">
                  <Badge 
                    variant="outline"
                    style={{ 
                      borderColor: getStatusColor(result.status),
                      color: getStatusColor(result.status)
                    }}
                  >
                    {result.status}
                  </Badge>
                  <span className="text-sm font-semibold">
                    {Math.round(result.confidence * 100)}% confidence
                  </span>
                </div>
                
                <p className="text-xs text-muted-foreground flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {new Date(result.timestamp).toLocaleString()}
                </p>
                
                <p className="text-sm mt-2 line-clamp-2">
                  {result.explanation}
                </p>
              </div>

              <div className="flex gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onView(result)}
                >
                  <Eye className="w-4 h-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onDelete(result.id)}
                >
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
};
