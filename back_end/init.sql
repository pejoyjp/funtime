CREATE TABLE cardiff_activities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    activity_name VARCHAR(100) NOT NULL,
    rating DECIMAL(3,1) NOT NULL,
    activity_type VARCHAR(50) NOT NULL,
    highlights TEXT,
    user_review TEXT
);
-- 1. Active Reality
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Active Reality', 5.0, 'Game & Entertainment Center', 
'Provides immersive experiences like zombie-themed games, suitable for kids and adults. Staff like Chelsea assist with equipment setup and offer tips.',
'Super fun! Kids had a blast, and we’ll definitely be back!');

-- 2. Lumberjack Axe Throwing Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Lumberjack Axe Throwing Cardiff', 5.0, 'Game & Entertainment Center', 
'Great for group events (e.g., family gatherings, 60th birthday parties). Coaches are friendly and teach throwing techniques.',
'Brought so much fun to my mom’s birthday! Coaches were professional.');

-- 3. Escape Rooms Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Escape Rooms Cardiff', 4.9, 'Escape Game', 
'Thrilling experience with friendly staff who provide clear info; a must-try activity.',
'An exciting experience! Will definitely visit again.');

-- 4. Exitus Escape Rooms
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Exitus Escape Rooms', 4.9, 'Escape Game, Game & Entertainment Center', 
'Hosts like Will are professional and fun, enhancing the overall experience.',
'Super fun! Thanks to Will for making it awesome.');

-- 5. Taff Valley Quad Bike & Activity Centre
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Taff Valley Quad Bike & Activity Centre', 4.8, 'Outdoor Activity, Off-Road & ATV Tracks', 
'Ideal for family outings with quad bike experiences; owner Hopkins is humorous and provides professional guidance.',
'Had a great day with family! Loved quad biking for the first time.');

-- 6. Welsh Games
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Welsh Games', 4.8, 'Game & Entertainment Center', 
'Staff member Andrew offers excellent service throughout, making the activity enjoyable.',
'Andrew was amazing! Fun from start to finish.');

-- 7. Boulders Indoor Climbing Centre
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Boulders Indoor Climbing Centre', 4.7, 'Game & Entertainment Center', 
'Safe and fun indoor climbing suitable for all ages, with great team service.',
'Thanks to the Boulders team for an awesome experience! Will be back.');

-- 8. Treetop Golf Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Treetop Golf Cardiff', 4.6, 'Mini Golf', 
'Located in the city center, perfect for relaxing after shopping; great for families or friends.',
'Highly recommended! Had a blast—perfect for unwinding.');

-- 9. Amdani Fitertainment Park - Ninja Obstacle Course
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Amdani Fitertainment Park - Ninja Obstacle Course', 4.6, 'Game & Entertainment Center', 
'Inflatable areas and obstacle courses offer fun for those who enjoy physical challenges.',
'The inflatable zone was amazing! So many obstacles—super fun.');

-- 10. Mountain View Ranch
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Mountain View Ranch', 4.4, 'Playground, Game & Entertainment Center', 
'Features a park, treehouse, zipline, trampoline, and fairy garden—ideal for family outings.',
'Lots of kid-friendly facilities! Treehouse and zipline kept the kids entertained.');

-- 11. Delta Force Paintball Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Delta Force Paintball Cardiff', 4.4, 'Game & Entertainment Center', 
'Suited for friend or family gatherings (e.g., stag do), with well-organized events.',
'Great day with friends! Well-organized experience.');

-- 12. Football Fiesta
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Football Fiesta', 4.4, 'Sports Complex', 
'Good facilities and friendly staff, ideal for kids to engage in football.',
'Well-set-up! Kids can tour the football pitch too. Will return.');

-- 13. Roxy Lanes Cardiff The Friary
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Roxy Lanes Cardiff The Friary', 4.4, 'Bowling Alley, Karaoke Bar', 
'Great atmosphere for midweek or weekend gatherings, offering bowling and karaoke.',
'Went midweek—spacious and fun! Recommend for weekends.');

-- 14. Cefn Mably Farm Park
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Cefn Mably Farm Park', 4.1, 'Farm, Game & Entertainment Center', 
'Features farm animals, soft play areas, and tasty food—perfect for family outings.',
'Soft play area was great, and the farm itself was fun. Food was delicious!');

-- 15. Cardiff City Stadium
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Cardiff City Stadium', 4.1, 'Sports Complex', 
'Enjoyable stadium tours for football fans, potentially inspiring interest in watching matches.',
'After the tour, I plan to watch my first football match on TV!');

-- 16. Vindico Arena
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Vindico Arena', 4.1, 'Sports Complex, Arena & Stadium', 
'Comfortable ice rink with good ice quality for skating enthusiasts.',
'Found comfy skates and a large rink—great skating experience!');

-- 17. Boom Battle Bar Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Boom Battle Bar Cardiff', 4.1, 'Game & Entertainment Center', 
'Staff like Jay and Cornel provide excellent service; offers various games for groups.',
'Top-notch service! The best game spot in town—highly recommended.');

-- 18. Mambo Play Centre
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Mambo Play Centre', 4.2, 'Game & Entertainment Center', 
'Ideal for kids’ parties; staff like Vicky are thoughtful, creating memorable experiences.',
'Threw the best party for my son and his friends! Thank you, Vicky.');

-- 19. Infinity Trampoline Park Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Infinity Trampoline Park Cardiff', 4.3, 'Game & Entertainment Center', 
'Kid-friendly and inclusive, offering joyful bouncing experiences.',
'Perfect for kids—full of fun!');

-- 20. TeamSport Indoor Go Karting Cardiff
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('TeamSport Indoor Go Karting Cardiff', 3.9, 'Game & Entertainment Center', 
'Safe and thrilling indoor go-karting; the team prioritizes safety, suitable for racing enthusiasts.',
'Great place! Will visit again. The team ensured safety.');

-- Other Popular Activities
INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('The Red Dragon Centre', 3.9, 'Entertainment Complex', 
'Good bowling experience for friends.',
'');

INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('BUZZ Parks Cardiff', 3.9, 'Outdoor Play Area', 
'Offers 2 hours of non-stop exercise and fun for kids.',
'');

INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Gol Football Centre', 4.0, 'Sports Complex', 
'Friendly atmosphere, ideal for birthday parties.',
'');

INSERT INTO cardiff_activities (activity_name, rating, activity_type, highlights, user_review)
VALUES ('Parc All Weather Play', 4.0, 'Playground', 
'Provides physical and imaginative games for children.',
'');