package kawauchi.test.dice;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;

@Controller
public class DiceDungeonController {

	private static final String SESSION_ATTRIBUTE = "diceDungeonState";

	private final DiceDungeonService diceDungeonService;

	public DiceDungeonController(DiceDungeonService diceDungeonService) {
		this.diceDungeonService = diceDungeonService;
	}

	@GetMapping("/dice-dungeon/start")
	public String showStartPage(HttpServletRequest request, Model model) {
		HttpSession session = request.getSession(false);
		if (session != null && session.getAttribute(SESSION_ATTRIBUTE) != null) {
			return "redirect:/dice-dungeon";
		}

		model.addAttribute("started", false);
		return "dice-dungeon";
	}

	@PostMapping("/dice-dungeon/start")
	public String startDungeon(HttpSession session) {
		if (session.getAttribute(SESSION_ATTRIBUTE) == null) {
			session.setAttribute(SESSION_ATTRIBUTE, diceDungeonService.createInitialState());
		}
		return "redirect:/dice-dungeon";
	}

	@GetMapping("/dice-dungeon")
	public String showDungeon(HttpSession session, Model model) {
		Object state = session.getAttribute(SESSION_ATTRIBUTE);
		if (!(state instanceof DiceDungeonService.DungeonState dungeonState)) {
			return "redirect:/dice-dungeon/start";
		}

		model.addAttribute("started", true);
		model.addAttribute("dungeon", dungeonState);
		return "dice-dungeon";
	}
}