import { expect, test } from "./fixtures";

test("si el catálogo falla, permite reintentar", async ({ page, backend }) => {
  backend.catalogDown = true;
  await page.goto("/");
  await expect(page.getByRole("alert").filter({ hasText: "no está disponible" })).toBeVisible();
  backend.catalogDown = false;
  await page.getByRole("button", { name: "Reintentar" }).click();
  await expect(page.getByRole("article")).toHaveCount(20);
});

test("una tela retirada se explica en la ficha", async ({ page, backend }) => {
  backend.productGone = true;
  await page.goto("/");
  await page.getByRole("article").first().getByRole("button").first().click();
  await expect(page.getByRole("dialog")).toContainText("no existe o no está a la venta");
  await expect(page.getByRole("button", { name: "Reintentar" })).toBeHidden();
});

test.describe("en celular", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("no hay desplazamiento horizontal", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("article")).toHaveCount(20);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
  });
});
