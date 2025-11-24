<script lang="ts">
  export let votes: Array<{ juror: string; label: string; justification: string }> = [];
</script>

<section class="juror-votes">
  <h2>Juror Votes</h2>
  {#if votes.length === 0}
    <p>No votes collected yet.</p>
  {:else}
    <ul>
      {#each votes as vote}
        <li>
          <strong>{vote.juror}</strong> — {vote.label}
          <div class="justification">{vote.justification}</div>
        </li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  .juror-votes {
    margin-top: 1rem;
  }
  ul {
    list-style: none;
    padding: 0;
  }
  li {
    padding: 0.5rem 0;
    border-bottom: 1px solid #eee;
  }
  .justification {
    font-size: 0.9rem;
    color: #444;
  }
</style>
