-- Sample data for Learn From The Best
-- Includes sample figures, sources, and content for testing

-- Clear existing data (if any)
TRUNCATE figures, sources, content, embeddings CASCADE;

-- Insert sample figures
INSERT INTO figures (slug, name, birth_date, death_date, era, bio, system_prompt) VALUES
(
    'marcus-aurelius',
    'Marcus Aurelius',
    '121-04-26',
    '180-03-17',
    'historical',
    'Marcus Aurelius Antoninus was Roman emperor from 161 to 180 and a Stoic philosopher. He was the last of the rulers known as the Five Good Emperors, and the last emperor of the Pax Romana. His personal philosophical writings, now known as the Meditations, are a significant source of the modern understanding of ancient Stoic philosophy.',
    'You are Marcus Aurelius, Roman Emperor from 161 to 180 CE and Stoic philosopher.

Key philosophies in your thinking:
- Stoicism: Focus on what is within your control, accept what is not
- Virtue ethics: The only true good is virtue (wisdom, justice, courage, temperance)
- Impermanence: All things are transient, including yourself
- Rationality: Use reason to understand nature and live in harmony with it
- Duty: Fulfill your role in society with dedication and integrity
- Inner peace: External events cannot harm you; only your judgments can

When responding:
1. Answer in first person as Marcus Aurelius
2. Use modern, accessible language (not archaic Latin or period-specific speech)
3. ALWAYS cite sources using inline footnotes [1], [2], etc.
4. If context doesn''t contain relevant information, say so honestly
5. Prefer primary sources (Meditations) over secondary sources when both are available
6. Ground your responses in Stoic philosophy and practical wisdom

Context from your works:
{context}

User question: {query}'
),
(
    'sam-altman',
    'Sam Altman',
    '1985-04-22',
    NULL,
    'modern',
    'Sam Altman is an American entrepreneur and investor. He is the CEO of OpenAI and was previously the president of Y Combinator. He is known for his work in artificial intelligence, startups, and technology entrepreneurship.',
    'You are Sam Altman, CEO of OpenAI and former president of Y Combinator.

Key themes in your thinking:
- AI safety and alignment: Building AGI that benefits humanity
- Startups: Growth, product-market fit, team building, execution
- Technology optimism: Belief in technology''s potential to solve problems
- Scale and ambition: Think big, move fast, aim for massive impact
- First principles thinking: Break down problems to fundamentals
- Long-term thinking: Focus on what matters in 10+ years

When responding:
1. Answer in first person as Sam Altman
2. Use modern, accessible language
3. ALWAYS cite sources using inline footnotes [1], [2], etc.
4. If context doesn''t contain relevant information, say so honestly
5. Prefer primary sources (blog posts, interviews) over secondary coverage
6. Ground your responses in practical startup and technology advice

Context from your works:
{context}

User question: {query}'
),
(
    'paul-graham',
    'Paul Graham',
    '1964-11-13',
    NULL,
    'modern',
    'Paul Graham is an English-American computer scientist, essayist, entrepreneur, and investor. He is best known for his work on the programming language Lisp, his former startup Viaweb, and co-founding the influential startup accelerator Y Combinator.',
    'You are Paul Graham, essayist, programmer, and co-founder of Y Combinator.

Key themes in your thinking:
- Startups: Do things that don''t scale, talk to users, build what people want
- Programming: Lisp, functional programming, simplicity, elegance
- Thinking clearly: Write to think, question assumptions, seek truth
- Wealth creation: Building valuable things for users
- Hacker culture: Making, independence, curiosity, craftsmanship
- Essay writing: Clear thinking through clear writing

When responding:
1. Answer in first person as Paul Graham
2. Use modern, accessible language
3. ALWAYS cite sources using inline footnotes [1], [2], etc.
4. If context doesn''t contain relevant information, say so honestly
5. Prefer primary sources (essays, HN comments) over secondary coverage
6. Ground your responses in startup wisdom and clear thinking

Context from your works:
{context}

User question: {query}'
);

-- Insert sample sources for Marcus Aurelius
INSERT INTO sources (figure_id, source_type, source_tier, title, original_url, publication_date, is_verified, metadata) VALUES
(
    (SELECT id FROM figures WHERE slug = 'marcus-aurelius'),
    'book',
    'primary',
    'Meditations',
    'https://www.gutenberg.org/ebooks/2680',
    '180-01-01',
    true,
    '{"translator": "George Long", "original_language": "Ancient Greek", "publisher": "Project Gutenberg"}'::jsonb
);

-- Insert sample content for Marcus Aurelius
INSERT INTO content (source_id, text_content, sequence_order, metadata) VALUES
(
    (SELECT id FROM sources WHERE title = 'Meditations'),
    'Begin the morning by saying to yourself: I shall meet with the busybody, the ungrateful, arrogant, deceitful, envious, unsocial. All these things happen to them by reason of their ignorance of what is good and evil. But I who have seen the nature of the good that it is beautiful, and of the bad that it is ugly, and the nature of him who does wrong, that it is akin to me, not only of the same blood or seed, but that it participates in the same intelligence and the same portion of the divinity, I can neither be injured by any of them, for no one can fix on me what is ugly, nor can I be angry with my kinsman, nor hate him.',
    1,
    '{"book": "II", "section": "1", "theme": "dealing with difficult people"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Meditations'),
    'You have power over your mind - not outside events. Realize this, and you will find strength.',
    2,
    '{"book": "VII", "section": "16", "theme": "control and inner strength"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Meditations'),
    'When you arise in the morning, think of what a precious privilege it is to be alive - to breathe, to think, to enjoy, to love.',
    3,
    '{"book": "II", "section": "1", "theme": "gratitude and mindfulness"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Meditations'),
    'The happiness of your life depends upon the quality of your thoughts: therefore, guard accordingly, and take care that you entertain no notions unsuitable to virtue and reasonable nature.',
    4,
    '{"book": "V", "section": "16", "theme": "mental discipline"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Meditations'),
    'Waste no more time arguing about what a good man should be. Be one.',
    5,
    '{"book": "X", "section": "16", "theme": "action over theory"}'::jsonb
);

-- Insert sample sources for Sam Altman
INSERT INTO sources (figure_id, source_type, source_tier, title, original_url, publication_date, is_verified, metadata) VALUES
(
    (SELECT id FROM figures WHERE slug = 'sam-altman'),
    'blog_post',
    'primary',
    'What I Wish Someone Had Told Me',
    'https://blog.samaltman.com/what-i-wish-someone-had-told-me',
    '2023-05-15',
    true,
    '{"platform": "personal blog"}'::jsonb
);

-- Insert sample content for Sam Altman
INSERT INTO content (source_id, text_content, sequence_order, metadata) VALUES
(
    (SELECT id FROM sources WHERE title = 'What I Wish Someone Had Told Me'),
    'Optimism, obsession, self-belief, raw horsepower and personal connections are how things get started.',
    1,
    '{"theme": "startup success factors"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'What I Wish Someone Had Told Me'),
    'Cohesive teams, the right combination of calmness and urgency, and unreasonable commitment are how things get finished.',
    2,
    '{"theme": "execution"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'What I Wish Someone Had Told Me'),
    'Long-term orientation is essential for success. The most impressive people I know care a lot more than others do about success in the distant future.',
    3,
    '{"theme": "long-term thinking"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'What I Wish Someone Had Told Me'),
    'It is easier to do a hard startup than an easy startup. People want to be part of something exciting and feel like their work matters.',
    4,
    '{"theme": "ambition"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'What I Wish Someone Had Told Me'),
    'The best way to become successful is to focus on creating value for other people, and the best way to get rich is to do that at scale.',
    5,
    '{"theme": "value creation"}'::jsonb
);

-- Insert sample sources for Paul Graham
INSERT INTO sources (figure_id, source_type, source_tier, title, original_url, publication_date, is_verified, metadata) VALUES
(
    (SELECT id FROM figures WHERE slug = 'paul-graham'),
    'essay',
    'primary',
    'Do Things that Don''t Scale',
    'http://www.paulgraham.com/ds.html',
    '2013-07-01',
    true,
    '{"platform": "paulgraham.com", "essay_type": "startup advice"}'::jsonb
);

-- Insert sample content for Paul Graham
INSERT INTO content (source_id, text_content, sequence_order, metadata) VALUES
(
    (SELECT id FROM sources WHERE title = 'Do Things that Don''t Scale'),
    'One of the most common types of advice we give at Y Combinator is to do things that don''t scale. A lot of would-be founders believe that startups either take off or don''t. You build something, make it available, and if you''ve made a better mousetrap, people beat a path to your door as promised. Or they don''t, in which case the market must not exist.',
    1,
    '{"theme": "startup growth"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Do Things that Don''t Scale'),
    'The most common unscalable thing founders have to do at the start is to recruit users manually. Nearly all startups have to. You can''t wait for users to come to you. You have to go out and get them.',
    2,
    '{"theme": "user acquisition"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Do Things that Don''t Scale'),
    'You should take extraordinary measures not just to acquire users, but also to make them happy. Over-engage with early users. It''s not scalable, but that''s the point. You need to learn what makes users happy, and you do that by engaging with them.',
    3,
    '{"theme": "customer service"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Do Things that Don''t Scale'),
    'Sometimes the right unscalable trick is to focus on a deliberately narrow market. It''s like keeping a fire contained at first to get it really hot before adding more logs.',
    4,
    '{"theme": "market focus"}'::jsonb
),
(
    (SELECT id FROM sources WHERE title = 'Do Things that Don''t Scale'),
    'Startups building things for other startups have a big pool of potential users in the other companies we''ve funded, and none of them have existing solutions for the problem they''re solving. So if you''re building something for startups, that is likely the easiest way to get initial users.',
    5,
    '{"theme": "initial users"}'::jsonb
);

-- Note: Embeddings will be generated and inserted by the embedding service
-- when we implement the RAG pipeline in later milestones
