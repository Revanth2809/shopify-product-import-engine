export default function FileUpload({ onFileSelect }) {
    return (
      <div className="section">
        <h3>Upload CSV</h3>
        <input
          type="file"
          accept=".csv"
          onChange={(e) => onFileSelect(e.target.files[0])}
        />
      </div>
    );
  }
  