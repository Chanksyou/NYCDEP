import "@testing-library/jest-dom/vitest";
import { afterEach, vi } from "vitest";
import { cleanup } from "@testing-library/react";

// Force offline deterministic fixture mode in unit tests
process.env.NEXT_PUBLIC_USE_FIXTURES = "true";

// Quietly return null for WebGL canvas checks in jsdom
Object.defineProperty(HTMLCanvasElement.prototype, "getContext", {
  writable: true,
  value: vi.fn(() => null),
});

// Prevent jsdom navigation warnings when testing Blob JSON downloads
Object.defineProperty(HTMLAnchorElement.prototype, "click", {
  writable: true,
  value: vi.fn(),
});

if (typeof URL.createObjectURL !== "function") {
  Object.defineProperty(URL, "createObjectURL", {
    writable: true,
    value: vi.fn(() => "blob:myblock-dep-ll35"),
  });
}

if (typeof URL.revokeObjectURL !== "function") {
  Object.defineProperty(URL, "revokeObjectURL", {
    writable: true,
    value: vi.fn(),
  });
}

afterEach(() => {
  cleanup();
  document.documentElement.dir = "ltr";
  document.documentElement.lang = "en";
});
