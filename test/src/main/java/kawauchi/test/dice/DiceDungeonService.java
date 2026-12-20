package kawauchi.test.dice;

import org.springframework.stereotype.Service;

@Service
public class DiceDungeonService {

	public DungeonState createInitialState() {
		return new DungeonState(1, 20, 20, 2, 2);
	}

	public record DungeonState(
			int currentFloor,
			int currentHp,
			int maxHp,
			int healingItems,
			int rerollItems) {
	}
}