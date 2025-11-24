<script lang="ts">
  export let data: { trialId?: string } = {};
  const trialId = data.trialId || 'placeholder-trial';
  const transcript = [
    { role: 'prosecutor', content: 'Question for the defendant' },
    { role: 'defendant', content: 'Defendant response recorded.' }
  ];
</script>

<section class="round-view">
  <header>
    <h1>Trial {trialId} – Rounds</h1>
    <p>Live transcript and vote capture</p>
  </header>

  <div class="transcript">
    {#each transcript as message}
      <p class={`message ${message.role}`}>
        <strong>{message.role}:</strong> {message.content}
      </p>
    {/each}
  </div>
</section>

<style>
  .round-view {
    padding: 1rem;
  }
  .transcript {
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 1rem;
    background: #fafafa;
  }
  .message {
    margin: 0.25rem 0;
  }
  .message.prosecutor {
    color: #005;
  }
  .message.defendant {
    color: #044;
  }
</style>
