import { useState } from "react";
import { Upload } from "lucide-react";
import { FileUpload } from "@/components/FileUpload";
import { ManualEntryForm } from "@/components/ManualEntryForm";
import { PredictionResults } from "@/components/PredictionResults";
import { HistoryPanel } from "@/components/HistoryPanel";
import { Card } from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import type { ExoplanetData, PredictionResult } from "@/types/exoplanet";

const Index = () => {
  const [formData, setFormData] = useState<ExoplanetData>({});
  const [isLoading, setIsLoading] = useState(false);
  const [currentResult, setCurrentResult] = useState<PredictionResult | null>(null);
  const [history, setHistory] = useState<PredictionResult[]>([]);
  const { toast } = useToast();

  const handleFileDataLoaded = (data: ExoplanetData) => {
    setFormData(data);
    toast({
      title: "Data loaded",
      description: "File data has been loaded into the form.",
    });
  };

  const mockPredict = async (): Promise<PredictionResult> => {
    // Simulate AI prediction - replace with actual API call
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    const statuses: Array<'CANDIDATE' | 'CONFIRMED' | 'FALSE POSITIVE' | 'REFUTED'> = 
      ['CANDIDATE', 'CONFIRMED', 'FALSE POSITIVE', 'REFUTED'];
    const randomStatus = statuses[Math.floor(Math.random() * statuses.length)];
    
    const scores = {
      candidate: Math.random() * 0.5,
      confirmed: Math.random() * 0.5,
      falsePositive: Math.random() * 0.3,
      refuted: Math.random() * 0.2,
    };
    
    // Normalize scores to sum to 1
    const total = Object.values(scores).reduce((a, b) => a + b, 0);
    Object.keys(scores).forEach(key => {
      scores[key as keyof typeof scores] /= total;
    });

    const confidence = Math.max(...Object.values(scores));

    return {
      id: Date.now().toString(),
      status: randomStatus,
      confidence,
      confidenceScores: scores,
      explanation: `This system is predicted as ${randomStatus} based on the analysis of key orbital and stellar parameters. The high ${formData.pl_ratror ? 'pl_ratror value' : 'orbital characteristics'} and ${formData.feat_tran_and_rv ? 'presence of both transit and RV signals' : 'detection method flags'} strongly correlate with confirmed exoplanet systems. The stellar parameters (effective temperature: ${formData.st_teff || 'N/A'} K, radius: ${formData.st_rad || 'N/A'} solar radii) indicate a stable host star conducive to planet formation.`,
      keyFeatures: [
        { name: 'pl_ratror', value: formData.pl_ratror || 0, importance: 0.85 },
        { name: 'feat_tran_and_rv', value: formData.feat_tran_and_rv || 0, importance: 0.72 },
        { name: 'pl_orbsmax', value: formData.pl_orbsmax || 0, importance: 0.68 },
        { name: 'st_teff', value: formData.st_teff || 0, importance: 0.55 },
      ],
      timestamp: new Date(),
      inputData: formData,
    };
  };

  const handlePredict = async () => {
    setIsLoading(true);
    try {
      const result = await mockPredict();
      setCurrentResult(result);
      setHistory(prev => [result, ...prev]);
      
      toast({
        title: "Prediction complete",
        description: `Status: ${result.status} (${Math.round(result.confidence * 100)}% confidence)`,
      });
    } catch (error) {
      toast({
        title: "Prediction failed",
        description: "An error occurred while processing your request.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownload = () => {
    if (!currentResult) return;
    
    const dataStr = JSON.stringify(currentResult, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `prediction-${currentResult.id}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleViewHistory = (result: PredictionResult) => {
    setCurrentResult(result);
    setFormData(result.inputData);
  };

  const handleDeleteHistory = (id: string) => {
    setHistory(prev => prev.filter(item => item.id !== id));
    if (currentResult?.id === id) {
      setCurrentResult(null);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b bg-card shadow-sm">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-primary/60 bg-clip-text text-transparent">
            Exoplanet Prediction System
          </h1>
          <p className="text-muted-foreground mt-1">
            AI-powered classification and analysis of exoplanet candidates
          </p>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Input (2 columns wide) */}
          <div className="lg:col-span-2 space-y-6">
            {/* File Upload - Primary method */}
            <FileUpload onDataLoaded={handleFileDataLoaded} />
            
            {/* Manual Entry - Secondary/Optional */}
            <div className="relative">
              <div className="absolute -top-3 left-4 px-2 bg-background z-10">
                <span className="text-xs font-medium text-muted-foreground">
                  OR USE QUICK ENTRY
                </span>
              </div>
              <ManualEntryForm
                data={formData}
                onChange={setFormData}
                onPredict={handlePredict}
                isLoading={isLoading}
              />
            </div>
          </div>

          {/* Right Column - Results & History */}
          <div className="space-y-6">
            {currentResult ? (
              <PredictionResults 
                result={currentResult} 
                onDownload={handleDownload}
              />
            ) : (
              <Card className="p-8 text-center border-dashed">
                <div className="text-muted-foreground">
                  <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-muted/30 flex items-center justify-center">
                    <Upload className="w-8 h-8" />
                  </div>
                  <p className="font-medium mb-1">No prediction yet</p>
                  <p className="text-sm">Upload data or enter parameters to start</p>
                </div>
              </Card>
            )}
            
            <HistoryPanel
              history={history}
              onView={handleViewHistory}
              onDelete={handleDeleteHistory}
            />
          </div>
        </div>
      </main>
    </div>
  );
};

export default Index;
