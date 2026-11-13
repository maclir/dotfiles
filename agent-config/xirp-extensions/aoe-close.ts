import { homedir } from "node:os";
import type { ExtensionAPI } from "@spotify/snipe";

const script = `${homedir()}/.local/bin/aoe-close`;

export default function (xirp: ExtensionAPI) {
	const register = (name: string, description: string, args: string[]) =>
		xirp.registerCommand(name, {
			description,
			handler: async (_args, ctx) => {
				const result = await xirp.exec(script, args, { timeout: 30000 });
				if (result.code !== 0) {
					ctx.ui.notify(`aoe-close failed: ${(result.stdout + result.stderr).trim()}`, "error");
				}
			},
		});

	register("aoe-close", "Return to the aoe navigator and stop the current session", []);
	register(
		"aoe-close-clear",
		"Return to the aoe navigator, start a new session with /new, then stop the session",
		["/new"],
	);
}
