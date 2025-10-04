import { useState, useRef } from "react";
import { Upload, FileSpreadsheet, FileJson, AlertCircle, CheckCircle, Download } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import type { ExoplanetData } from "@/types/exoplanet";

interface FileUploadProps {
  onDataLoaded: (data: ExoplanetData) => void;
}

export const FileUpload = ({ onDataLoaded }: FileUploadProps) => {
  const [dragActive, setDragActive] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [errorMessage, setErrorMessage] = useState("");
  const [fileName, setFileName] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const downloadExampleCSV = () => {
    const exampleData = `pl_ratror,feat_tran_and_rv,pl_orbsmax,st_teff,pl_rade,rv_flag,tran_flag
0.0245,1,0.0485,5778,1.02,1,1`;
    
    const blob = new Blob([exampleData], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'example_exoplanet_data.csv';
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const parseFile = async (file: File) => {
    const fileType = file.name.split('.').pop()?.toLowerCase();
    setFileName(file.name);
    
    try {
      if (fileType === 'json') {
        const text = await file.text();
        const data = JSON.parse(text);
        onDataLoaded(data);
        setUploadStatus('success');
      } else if (fileType === 'csv') {
        const text = await file.text();
        const lines = text.trim().split('\n');
        
        if (lines.length < 2) {
          throw new Error('CSV file must contain headers and at least one data row');
        }
        
        const headers = lines[0].split(',').map(h => h.trim());
        const values = lines[1].split(',').map(v => v.trim());
        
        if (headers.length !== values.length) {
          throw new Error('Number of headers does not match number of values');
        }
        
        const data: any = {};
        headers.forEach((header, index) => {
          const value = values[index];
          if (value !== '' && value !== 'null' && value !== 'undefined') {
            data[header] = isNaN(Number(value)) ? value : Number(value);
          }
        });
        
        // Validate critical fields
        const missingCritical = [];
        if (data.pl_ratror === undefined) missingCritical.push('pl_ratror');
        if (data.feat_tran_and_rv === undefined) missingCritical.push('feat_tran_and_rv');
        
        if (missingCritical.length > 0) {
          setErrorMessage(`Warning: Missing recommended fields: ${missingCritical.join(', ')}`);
        }
        
        onDataLoaded(data);
        setUploadStatus('success');
      } else {
        throw new Error('Unsupported file type. Please upload CSV or JSON.');
      }
      if (!errorMessage) setErrorMessage("");
    } catch (error) {
      setUploadStatus('error');
      setErrorMessage(error instanceof Error ? error.message : 'Failed to parse file');
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      parseFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      parseFile(e.target.files[0]);
    }
  };

  return (
    <Card className="p-8 border-2 border-primary/20 shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold">Upload Your Data</h2>
          <p className="text-sm text-muted-foreground mt-1">
            Quick and easy - just drag and drop your CSV file
          </p>
        </div>
        <Button 
          variant="outline" 
          size="sm"
          onClick={downloadExampleCSV}
          className="flex items-center gap-2"
        >
          <Download className="w-4 h-4" />
          Example CSV
        </Button>
      </div>
      <div
        className={`border-2 border-dashed rounded-xl p-12 text-center transition-all ${
          dragActive 
            ? "border-primary bg-primary/10 scale-[1.02]" 
            : "border-border hover:border-primary/50 hover:bg-muted/30"
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          accept=".csv,.json"
          onChange={handleChange}
        />
        
        <Upload className="w-16 h-16 mx-auto mb-6 text-primary" />
        
        <p className="text-xl font-semibold mb-2">
          Drop your CSV or JSON file here
        </p>
        <p className="text-muted-foreground mb-6">
          or click to browse from your computer
        </p>
        
        <Button size="lg" onClick={() => fileInputRef.current?.click()}>
          <FileSpreadsheet className="w-4 h-4 mr-2" />
          Select File
        </Button>
        
        <div className="mt-6 flex items-center justify-center gap-6 text-sm">
          <div className="flex items-center gap-2 text-muted-foreground">
            <FileSpreadsheet className="w-5 h-5 text-primary" />
            <span>CSV Format</span>
          </div>
          <div className="flex items-center gap-2 text-muted-foreground">
            <FileJson className="w-5 h-5 text-primary" />
            <span>JSON Format</span>
          </div>
        </div>
      </div>

      {uploadStatus === 'success' && (
        <Alert className="mt-6 border-candidate bg-candidate/10">
          <CheckCircle className="h-4 w-4 text-candidate" />
          <AlertDescription className="text-candidate">
            <strong>{fileName}</strong> uploaded successfully! Data loaded and ready for prediction.
          </AlertDescription>
        </Alert>
      )}

      {uploadStatus === 'error' && (
        <Alert className="mt-6 border-destructive bg-destructive/10">
          <AlertCircle className="h-4 w-4 text-destructive" />
          <AlertDescription className="text-destructive">
            <strong>Error:</strong> {errorMessage}
          </AlertDescription>
        </Alert>
      )}
    </Card>
  );
};
