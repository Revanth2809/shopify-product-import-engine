export default function PreviewTable({ rows }) {
    if (!rows.length) return null;
  
    const headers = Object.keys(rows[0]);
  
    return (
      <div className="section">
        <h3>CSV Preview</h3>
        <table>
          <thead>
            <tr>
              {headers.map((h) => (
                <th key={h}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, 5).map((row, idx) => (
              <tr key={idx}>
                {headers.map((h) => (
                  <td key={h}>{row[h]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <p>Showing first 5 rows</p>
      </div>
    );
  }
  