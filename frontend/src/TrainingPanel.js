function TrainingPanel() {
  return (
    <section className="training-panel" aria-labelledby="training-panel-title">
      <div className="training-panel-heading">
        <div>
          <h3 id="training-panel-title">Train a classifier</h3>
          <p className="muted-text">
            The Random Forest pipeline and model records are ready, but training
            execution is disabled for this classroom checkpoint.
          </p>
        </div>
      </div>
      <button type="button" disabled aria-disabled="true">
        Training unavailable — rebuild the async services in Day 7
      </button>
    </section>
  );
}

export default TrainingPanel;
