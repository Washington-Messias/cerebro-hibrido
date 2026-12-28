/**
 * Browser-side credential routing helper.
 * Credentials remain in memory only: no localStorage, IndexedDB, URL, or logs.
 * The server/Worker remains the sole authority for actor identity.
 */
export function createCredentialSession({ founderKey, bobKey }) {
  if (typeof founderKey !== "string" || !founderKey.trim()) throw new Error("Chave do fundador ausente.");
  if (typeof bobKey !== "string" || !bobKey.trim()) throw new Error("Chave Bob/Muse ausente.");
  if (founderKey === bobKey) throw new Error("As credenciais do fundador e Bob precisam ser distintas.");

  const keys = { founder: founderKey, bob: bobKey };
  const keyFor = (operation) => {
    switch (operation) {
      case "create-order":
      case "decision": return keys.founder;
      case "debate":
      case "stance":
      case "read": return keys.bob;
      default: throw new Error("Operação sem rota de credencial autorizada.");
    }
  };

  return Object.freeze({
    headers(operation) {
      return { "x-api-key": keyFor(operation) };
    },
    clear() {
      keys.founder = "";
      keys.bob = "";
    },
  });
}

/**
 * Example:
 * const session = createCredentialSession({ founderKey, bobKey });
 * fetch(`${API}/api/orders/${id}/stance`, {
 *   method: "POST", headers: { ...session.headers("stance"), "content-type": "application/json" },
 *   body: JSON.stringify({ position: "consenso" })
 * });
 * Never send `actor`, `role`, or a client-selected identity as authentication.
 */
