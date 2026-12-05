import { expect, test } from "./fixtures";

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("filtra por color y uso, y borra los filtros", async ({ page }) => {
  const tiles = page.getByRole("article");
  await expect(tiles).toHaveCount(20);
  await page.getByRole("group", { name: "Color" }).getByRole("button", { name: "rojo" }).click();
  await page.getByRole("group", { name: "Uso" }).getByRole("button", { name: "cortinas" }).click();
  await expect(tiles).not.toHaveCount(20);
  await page.getByRole("button", { name: "Borrar filtros" }).click();
  await expect(tiles).toHaveCount(20);
  await expect(page.getByRole("button", { name: "todos" })).toHaveAttribute("aria-pressed", "true");
});

test("avisa cuando la búsqueda no encuentra nada", async ({ page }) => {
  await page.getByRole("searchbox").fill("seda marciana");
  await expect(page.getByText("Ninguna tela coincide")).toBeVisible();
  await expect(page.getByRole("article")).toHaveCount(0);
});

test("la ficha se abre con teclado, cambia de color, no hace saltar la vista y devuelve el foco", async ({ page }) => {
  const open = page.getByRole("article").first().getByRole("button").first();
  await open.focus();
  // Si al abrir se ocultara la barra de la página, la vista saltaría de lado.
  const frame = () =>
    page.evaluate(() => {
      const { overflowY, marginRight } = getComputedStyle(document.body);
      return { overflowY, marginRight, width: document.documentElement.clientWidth };
    });
  const before = await frame();
  await page.keyboard.press("Enter");

  const dialog = page.getByRole("dialog");
  await expect(dialog.getByRole("button", { name: "Cerrar" })).toBeFocused();
  await expect(dialog.getByRole("heading", { name: "Descripción" })).toBeVisible();
  expect(await frame()).toEqual(before);
  const title = dialog.getByRole("heading", { level: 2 });
  const name = await title.textContent();
  await dialog.getByRole("group", { name: "Colores" }).getByRole("button", { pressed: false }).first().click();
  await expect(title).not.toHaveText(name!);

  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(open).toBeFocused();
});
