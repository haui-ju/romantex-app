import { card, expect, failedAnswer, test } from "./fixtures";

const panel = "Asistente virtual";

test("muestra el historial guardado", async ({ page, backend }) => {
  backend.history = [{ id: "1", role: "assistant", parts: [{ type: "data-product_cards", data: { items: [card] } }] }];
  await page.goto("/");
  await page.getByRole("button", { name: "Abrir el asesor" }).click();
  await expect(page.getByRole("complementary", { name: panel }).getByRole("button", { name: card.nombre })).toBeVisible();
});

test("envía una pregunta, dibuja la respuesta y abre la ficha", async ({ page, backend }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Abrir el asesor" }).click();
  const chat = page.getByRole("complementary", { name: panel });
  const field = chat.getByRole("textbox", { name: "Tu mensaje" });
  await field.fill("Tela para sofá");
  await field.press("Shift+Enter");
  await field.pressSequentially("tengo gatos");
  await field.press("Enter");

  await expect(chat.getByRole("listitem")).toHaveCount(2);
  await expect(chat.getByRole("button", { name: "Comparar" })).toBeEnabled();
  expect(backend.sent).toEqual([{ mensaje: "Tela para sofá\ntengo gatos" }]);

  await chat.getByRole("button", { name: `Ver detalle de ${card.nombre}` }).click();
  await expect(page.getByRole("dialog").getByRole("heading", { level: 2 })).toContainText(card.nombre);
});

test("una pregunta de la portada llega al agente", async ({ page, backend }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Cortinas que oscurezcan" }).click();
  await expect(page.getByRole("complementary", { name: panel }).getByRole("listitem")).toHaveCount(2);
  expect(backend.sent).toEqual([{ mensaje: "Cortinas que oscurezcan" }]);
});

test("si el agente falla, se ve el aviso y el WhatsApp", async ({ page, backend }) => {
  backend.reply = failedAnswer;
  await page.goto("/");
  await page.getByRole("button", { name: "Cortinas que oscurezcan" }).click();
  const chat = page.getByRole("complementary", { name: panel });
  await expect(chat.getByRole("alert")).toHaveText("No pude generar la respuesta.");
  await expect(chat.getByRole("link", { name: /Hablar con un asesor/ })).toHaveAttribute("href", /wa\.me/);
});
