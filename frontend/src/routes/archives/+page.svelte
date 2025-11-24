<script lang="ts">
  const archives = [
    { id: "example-archive", trialId: "trial-1", created_at: "just now" }
  ];
</script>

<section class="archives">
  <h1>Archives</h1>
  {#if archives.length === 0}
    <p>No archives yet.</p>
  {:else}
    <ul>
      {#each archives as archive}
        <li>
          <strong>{archive.trialId}</strong> — {archive.created_at} (id: {archive.id})
        </li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  .archives {
    padding: 1rem;
  }
  ul {
    list-style: none;
    padding: 0;
  }
  li {
    padding: 0.5rem 0;
    border-bottom: 1px solid #eee;
  }
</style>
