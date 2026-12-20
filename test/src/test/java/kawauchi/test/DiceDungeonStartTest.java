package kawauchi.test;

import static org.hamcrest.Matchers.containsString;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import jakarta.servlet.http.HttpSession;
import kawauchi.test.dice.DiceDungeonService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.mock.web.MockHttpSession;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

@SpringBootTest
@AutoConfigureMockMvc
class DiceDungeonStartTest {

	@Autowired
	private MockMvc mockMvc;

	@Test
	void 開始操作で初期状態を表示する() throws Exception {
		MvcResult startResult = mockMvc.perform(post("/dice-dungeon/start")
				.with(user("player"))
				.with(csrf()))
			.andExpect(status().is3xxRedirection())
			.andExpect(redirectedUrl("/dice-dungeon"))
			.andReturn();

		MockHttpSession session = (MockHttpSession) startResult.getRequest().getSession(false);
		assertNotNull(session);

		mockMvc.perform(get("/dice-dungeon").with(user("player")).session(session))
				.andExpect(status().isOk())
				.andExpect(content().string(containsString("現在階")))
				.andExpect(content().string(containsString(">1</span>")))
				.andExpect(content().string(containsString("20</span>/<span")))
				.andExpect(content().string(containsString("回復アイテム")))
				.andExpect(content().string(containsString("振り直しアイテム")))
				.andExpect(content().string(containsString(">2</span>個")));
	}

	@Test
	void 探索画面を再読み込みしても開始状態を維持する() throws Exception {
		MvcResult startResult = mockMvc.perform(post("/dice-dungeon/start")
				.with(user("player"))
				.with(csrf()))
			.andExpect(status().is3xxRedirection())
			.andReturn();
		MockHttpSession session = (MockHttpSession) startResult.getRequest().getSession(false);
		assertNotNull(session);
		Object startedState = session.getAttribute("diceDungeonState");
		assertNotNull(startedState);

		mockMvc.perform(get("/dice-dungeon").with(user("player")).session(session))
				.andExpect(status().isOk())
				.andExpect(content().string(containsString("体力")));

		HttpSession reloadedSession = mockMvc.perform(get("/dice-dungeon")
				.with(user("player"))
				.session(session))
			.andExpect(status().isOk())
			.andExpect(content().string(containsString("20</span>/<span")))
			.andExpect(content().string(containsString("回復アイテム")))
			.andReturn()
			.getRequest()
			.getSession(false);

		assertNotNull(reloadedSession);
		assertSame(startedState, reloadedSession.getAttribute("diceDungeonState"));
		DiceDungeonService.DungeonState state = (DiceDungeonService.DungeonState) startedState;
		assertEquals(1, state.currentFloor());
		assertEquals(2, state.healingItems());
		assertEquals(2, state.rerollItems());
	}
}