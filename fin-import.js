/* MyLife – porównywanie nazw (v68). Import danych finansowych z pliku .xlsx został usunięty (od v35 bez wejścia w aplikacji);
   zostaje norm – małe litery bez polskich znaków, używane do filtrów i porównań nazw w Finansach. */
(function () {
  'use strict';
  // „Październik” → „pazdziernik”: małe litery bez polskich znaków, do porównań.
  const norm = (s) => String(s == null ? '' : s).toLocaleLowerCase('pl').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ł/g, 'l').replace(/\s+/g, ' ').trim();

  window.FinImport = { norm };
})();
