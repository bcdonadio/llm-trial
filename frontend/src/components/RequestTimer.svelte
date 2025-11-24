<script>
  export let label = "";
  export let elapsedMs = 0;
</script>

<div class="request-timer">
  <span>{label}</span>
  <span>{(elapsedMs / 1000).toFixed(1)}s</span>
</div>

<style>
  .request-timer {
    display: flex;
    gap: 0.5rem;
    font-family: sans-serif;
    font-size: 0.9rem;
  }
</style>
