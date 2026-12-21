---
name: orca-goal-manager
description: Coordinate an approved Autonomous Team goal using visible Orca chats and the project's YAML queue. Use for starting or resuming an approved goal in Orca.
---

# Управление целью в Orca

Используй установленный скилл `autonomous-team` и его порядок выполнения в режиме `orca`. Найди скилл через текущую сессию или пользовательский каталог навыков. Источник состояния цели — `.autonomous/<goal>/queue.yaml`, состав команды — `.autonomous/team.yaml`.

Проверь проект, существующую очередь, согласованные границы и действующий профиль через `$autonomous-team profile check`. Если профиль отсутствует, создай его через `$autonomous-team profile create` в режиме `orca`. При несовпадении режима согласуй изменение с владельцем действующего исполнения. Подготовку новой цели проводи через `goal prep md` или `goal prep gh`.

Для согласованного исполнения используй `$autonomous-team run <goal>`, для продолжения — `$autonomous-team resume <goal>`. Координируй назначения из исходного Chat через штатный `orchestration`. Следуй проверкам, правилам восстановления, независимой приёмке, управлению сессиями и фиксации доказательств из `autonomous-team`. При продолжении сверяй очередь и работающих агентов до новых назначений. Соблюдай согласованный маршрут проверок и полномочия владельца.
