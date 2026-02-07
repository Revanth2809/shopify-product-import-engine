export default function ImportResult({ result }) {
    if (!result) return null;
  
    const { summary, errors } = result;
  
    return (
      <div className="section">
        <h3>Import Result</h3>
  
        <p className="success">
          Products Created: {summary.products_created}
        </p>
        <p className="success">
          Products Updated: {summary.products_updated}
        </p>
        <p className="success">
          Variants Created: {summary.variants_created}
        </p>
        <p className="success">
          Variants Updated: {summary.variants_updated}
        </p>
  
        {errors.length > 0 && (
          <>
            <h4>Errors</h4>
            <ul className="error">
              {errors.map((e, i) => (
                <li key={i}>{e}</li>
              ))}
            </ul>
          </>
        )}
      </div>
    );
  }
  