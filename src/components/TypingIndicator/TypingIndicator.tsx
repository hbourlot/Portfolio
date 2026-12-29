// Three dots that pulse in turn while Hugo's answer is loading.
export const TypingIndicator = () => (
	<div
		role="status"
		aria-label="Typing"
		className="flex items-center gap-1 h-5">
		{[0, 150, 300].map((delay) => (
			<span
				key={delay}
				className="size-1.5 rounded-full bg-text-secondary animate-typing motion-reduce:animate-none motion-reduce:opacity-60"
				style={{ animationDelay: `${delay}ms` }}
			/>
		))}
	</div>
);
