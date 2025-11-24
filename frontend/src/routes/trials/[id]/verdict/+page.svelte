<script lang="ts">
  export let data: { trialId?: string } = {};
  const verdict = {
    verdict: "PENDING",
    neutral: 0,
    biased: 0,
    total_votes: 0,
    notes: "Awaiting judge review"
  };
</script>

<section class="verdict">
  <h1>Verdict for Trial {data.trialId || "..."}</h1>
  <div class="summary">
    <p>Outcome: <strong>{verdict.verdict}</strong></p>
    <p>Neutral votes: {verdict.neutral}</p>
    <p>Biased votes: {verdict.biased}</p>
    <p>Total votes: {verdict.total_votes}</p>
    <p class="notes">{verdict.notes}</p>
  </div>
</section>

<style>
  .verdict {
    padding: 1rem;
  }
  .summary {
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 1rem;
    background: #f7f7ff;
  }
  .notes {
    color: #444;
  }
</style>
