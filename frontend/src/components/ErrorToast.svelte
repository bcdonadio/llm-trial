<script>
  export let message = "";
  export let code = "";
  export let visible = false;
</script>

{#if visible}
  <div class="error-toast">
    <p><strong>Error</strong>{code ? ` (${code})` : ""}</p>
    <p>{message}</p>
  </div>
{/if}

<style>
  .error-toast {
    position: fixed;
    bottom: 1rem;
    right: 1rem;
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #fca5a5;
    padding: 0.75rem 1rem;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    max-width: 320px;
    font-family: sans-serif;
  }
</style>
