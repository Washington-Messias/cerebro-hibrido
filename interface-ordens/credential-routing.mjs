/**
 * Interface "Cérebro Híbrido — Ordens" (space cerebro-hibrido-ordens) —
 * roteamento de credenciais por ação, adaptado do módulo de referência
 * do pacote "gargalos" (ui/credentials.js) ao fonte real da interface.
 *
 * Diferença deliberada em relação ao pacote: a interface real NÃO chama a
 * API pelo navegador nem guarda chave em memória de página. As ações rodam
 * no servidor do Space e a chave fica guardada só no servidor (ação
 * setapikey atual). A adaptação mantém esse desenho — mais seguro — e
 * separa a credencial única em duas, roteando cada ação para a sua:
 *
 *   founder -> createorder, founderdecision
 *   bob     -> adddebateentry, registerstance, registerdelivery,
 *              gptverdict, concludeorder, getboard, listorders, getorderstate
 *   local   -> createblock, designateblock, updateblock (orquestrador local,
 *              sem chamada à API de comunicação)
 *
 * A autorização continua sendo do servidor da API/Ponte: a credencial
 * errada recebe 403 (founder_only / author mismatch), sem fallback.
 */

export const ACTION_CREDENTIAL = Object.freeze({
  createorder: "founder",
  founderdecision: "founder",
  adddebateentry: "bob",
  registerstance: "bob",
  registerdelivery: "bob",
  gptverdict: "bob",
  concludeorder: "bob",
  getboard: "bob",
  listorders: "bob",
  getorderstate: "bob",
  createblock: "local",
  designateblock: "local",
  updateblock: "local",
});

/**
 * Resolve qual credencial guardada no servidor deve autenticar a ação.
 * `secrets` = { founderKey, bobKey } lidos das configurações do Space
 * (nunca enviados ao cliente). Retorna null para ações locais.
 */
export function credentialForAction(action, secrets) {
  const slot = ACTION_CREDENTIAL[action];
  if (!slot) throw new Error(`Ação sem rota de credencial autorizada: ${action}`);
  if (slot === "local") return null;
  const key = slot === "founder" ? secrets?.founderKey : secrets?.bobKey;
  if (typeof key !== "string" || !key.trim()) {
    throw new Error(`Credencial ${slot} não configurada no servidor da interface.`);
  }
  if (secrets?.founderKey && secrets?.bobKey && secrets.founderKey === secrets.bobKey) {
    throw new Error("As credenciais do fundador e do Bob precisam ser distintas.");
  }
  return key;
}

/** Headers de autenticação para a chamada server-side à Ponte/API. */
export function headersForAction(action, secrets) {
  const key = credentialForAction(action, secrets);
  return key ? { "x-api-key": key } : {};
}
