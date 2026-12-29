import { useEffect, useRef } from "react";
import { Navigate, useParams } from "react-router";
import { useConversations } from "../context/ConversationContext";
import { ConversationPage, Message, TypingIndicator } from "../components";

export default function Chat() {
	const { id } = useParams();
	const { conversations, addMessage, ask, pending } = useConversations();
	const conversation = conversations.find((c) => c.id === id);
	const isTyping = conversation ? pending.includes(conversation.id) : false;

	const bottomRef = useRef<HTMLDivElement>(null);
	const count = conversation?.messages.length;

	useEffect(() => {
		bottomRef.current?.scrollIntoView({ behavior: "smooth" });
	}, [count, isTyping]);

	if (!conversation)
		return (
			<Navigate
				to="/"
				replace
			/>
		);

	return (
		<ConversationPage
			title={conversation.messages[0].text.slice(0, 40)}
			onSend={(text) => {
				addMessage(conversation.id, { role: "user", text });
				ask(conversation.id, text);
			}}>
			{conversation.messages.map((m, i) => (
				<Message
					key={i}
					role={m.role}>
					{m.text}
				</Message>
			))}
			{isTyping && <TypingIndicator />}
			<div ref={bottomRef} />
		</ConversationPage>
	);
}
