import { useState } from "react";
import FileUpload from "./components/FileUpload";
import PreviewTable from "./components/PreviewTable";
import ImportResult from "./components/ImportResult";
import { importProducts } from "./api";
import "./styles.css";

function App() {
  const [file, setFile] = useState(null);
  const [previewRows, setPreviewRows] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileSelect = (file) => {
    setFile(file);
    setResult(null);

    const reader = new FileReader();
    reader.onload = (e) => {
      const lines = e.target.result.split(/\r?\n/);
      const headers = lines[0].split(",");

      const rows = lines.slice(1, 6).map((line) => {
        const values = line.split(",");
        let row = {};
        headers.forEach((h, i) => {
          row[h] = values[i];
        });
        return row;
      });

      setPreviewRows(rows);
    };

    reader.readAsText(file);
  };

  const handleImport = async () => {
    try {
      setLoading(true);
      const res = await importProducts(file);
      setResult(res);
    } catch (error) {
      console.error(error);
      alert("Import failed. Please check if backend is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h1>Shopify Product Import Engine</h1>

      <FileUpload onFileSelect={handleFileSelect} />
      <PreviewTable rows={previewRows} />

      {file && (
        <div className="section">
          <button onClick={handleImport} disabled={loading}>
            {loading ? "Importing..." : "Start Import"}
          </button>
        </div>
      )}

      <ImportResult result={result} />
    </div>
  );
}

export default App;
