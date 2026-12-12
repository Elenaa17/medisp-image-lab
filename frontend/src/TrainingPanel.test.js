import React, { act } from "react";
import { createRoot } from "react-dom/client";

import TrainingPanel from "./TrainingPanel";

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

test("keeps training execution disabled until the Day 7 services are rebuilt", async () => {
  const container = document.createElement("div");
  const root = createRoot(container);
  await act(async () => root.render(<TrainingPanel />));

  expect(container.textContent).toContain("Random Forest pipeline and model records are ready");
  const button = container.querySelector("button");
  expect(button.disabled).toBe(true);
  expect(button.textContent).toContain("rebuild the async services in Day 7");

  await act(async () => root.unmount());
});
