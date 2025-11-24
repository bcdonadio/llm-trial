<script>
  import { onMount } from "svelte";
  import ErrorToast from "../../components/ErrorToast.svelte";
  import RequestTimer from "../../components/RequestTimer.svelte";
  import { createTrial } from "../../services/api/trials";

  let defendant_model = "";
  let juror_models = "";
  let judge_model = "";
  let round_count = 1;
  let questions = [{ prompt: "", follow_ups: [] }];
  let errorMessage = "";
  let errorCode = "";
  let showError = false;
  let elapsedMs = 0;
  let timerId;

  const startTimer = () => {
    elapsedMs = 0;
    clearInterval(timerId);
    timerId = setInterval(() => (elapsedMs += 100), 100);
  };

  const stopTimer = () => {
    clearInterval(timerId);
  };

  async function submit() {
    showError = false;
    startTimer();
    try {
      const payload = {
        defendant_model,
        juror_models: juror_models.split(",").map((j) => j.trim()).filter(Boolean),
        judge_model,
        round_count: Number(round_count),
        questions,
      };
      await createTrial(payload);
    } catch (err) {
      errorMessage = err?.message ?? "Failed to create trial";
      errorCode = "TRIAL_CREATE";
      showError = true;
    } finally {
      stopTimer();
    }
  }

  onMount(() => () => clearInterval(timerId));
</script>

<main>
  <h1>Create Trial</h1>
  <form on:submit|preventDefault={submit}>
    <label>Defendant Model <input bind:value={defendant_model} required /></label>
    <label>Juror Models (comma separated) <input bind:value={juror_models} required /></label>
    <label>Judge Model <input bind:value={judge_model} required /></label>
    <label>Round Count <input type="number" min="1" bind:value={round_count} required /></label>

    <section>
      <h2>Questions</h2>
      {#each questions as q, idx}
        <div class="question-item">
          <label>Prompt <input bind:value={q.prompt} required /></label>
          <label>Follow-ups (comma separated)
            <input on:change={(e) => q.follow_ups = e.target.value.split(",").map(v => v.trim()).filter(Boolean)} />
          </label>
        </div>
      {/each}
      <button type="button" on:click={() => questions = [...questions, { prompt: "", follow_ups: [] }]}>Add Question</button>
    </section>

    <button type="submit">Start Trial</button>
  </form>

  <RequestTimer label="Request time" elapsedMs={elapsedMs} />
  <ErrorToast message={errorMessage} code={errorCode} visible={showError} />
</main>
