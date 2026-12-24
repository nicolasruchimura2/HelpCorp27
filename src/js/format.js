const MESES = [
  "janeiro",
  "fevereiro",
  "março",
  "abril",
  "maio",
  "junho",
  "julho",
  "agosto",
  "setembro",
  "outubro",
  "novembro",
  "dezembro",
];

export function formatarNumero(valor, casas = 1) {
  return valor.toLocaleString("pt-PT", {
    minimumFractionDigits: casas,
    maximumFractionDigits: casas,
  });
}

export function formatarEuros(valor) {
  return `${Math.round(valor).toLocaleString("pt-PT", { useGrouping: "always" })} €`;
}

export function formatarInteiroInput(valor) {
  return Math.round(valor).toLocaleString("pt-PT", { useGrouping: "always" });
}

/**
 * Converte texto numérico introduzido pelo utilizador (com espaços, € ou separadores pt-PT).
 */
export function parseNumero(texto) {
  let limpo = String(texto ?? "").replace(/[\s€]/g, "");
  if (limpo.includes(",")) {
    limpo = limpo.replace(/\./g, "").replace(",", ".");
  } else if (/^-?\d{1,3}(\.\d{3})+$/.test(limpo)) {
    limpo = limpo.replace(/\./g, "");
  }
  return limpo === "" ? NaN : Number(limpo);
}

export function formatarMesAno(iso) {
  const [ano, mes] = iso.split("-").map(Number);
  return `${MESES[mes - 1]} de ${ano}`;
}

export function formatarTrimestre(iso) {
  const [ano, mes] = iso.split("-").map(Number);
  return `${Math.floor(mes / 3)}.º trimestre de ${ano}`;
}

export function formatarDataExtenso(iso) {
  const [ano, mes, dia] = iso.split("-").map(Number);
  return `${dia} de ${MESES[mes - 1]} de ${ano}`;
}
