# Buffer: exploración
- Organización My organization id=6b1c92dd17cda702502687b8
  - youtube: GTA 6 Moments id=6b1c93035ead0a865da050cd

## CreatePostInput (INPUT_OBJECT)
- aiAssisted: Boolean
- assets: None
- channelId: ChannelId
- draftId: DraftId
- dueAt: DateTime
- ideaId: IdeaId
- metadata: PostInputMetaData
- mode: ShareMode
- needsApproval: Boolean
- saveToDraft: Boolean
- schedulingType: SchedulingType
- source: String
- tagIds: TagId
- text: String

## PostInputMetaData (INPUT_OBJECT)
- bluesky: BlueskyPostMetadataInput
- facebook: FacebookPostMetadataInput
- google: GoogleBusinessPostMetadataInput
- instagram: InstagramPostMetadataInput
- linkedin: LinkedInPostMetadataInput
- mastodon: MastodonPostMetadataInput
- pinterest: PinterestPostMetadataInput
- substack: SubstackPostMetadataInput
- threads: ThreadsPostMetadataInput
- tiktok: TikTokPostMetadataInput
- twitter: TwitterPostMetadataInput
- youtube: YoutubePostMetadataInput

## AssetInput (INPUT_OBJECT)
- document: DocumentAssetInput
- image: ImageAssetInput
- video: VideoAssetInput

## ShareMode (ENUM)
- enum addToQueue
- enum customScheduled
- enum shareNext
- enum shareNow

## SchedulingType (ENUM)
- enum automatic
- enum notification

## BlueskyPostMetadataInput (INPUT_OBJECT)
- linkAttachment: LinkAttachmentInput
- thread: ThreadedPostInput

## FacebookPostMetadataInput (INPUT_OBJECT)
- annotations: AnnotationInputFacebook
- firstComment: String
- linkAttachment: LinkAttachmentInput
- type: PostTypeFacebook

## GoogleBusinessPostMetadataInput (INPUT_OBJECT)
- detailsEvent: GoogleBusinessEventMetaDataInput
- detailsOffer: GoogleBusinessOfferMetaDataInput
- detailsWhatsNew: GoogleBusinessWhatsNewMetaDataInput
- title: String
- type: PostTypeGoogleBusiness

## InstagramPostMetadataInput (INPUT_OBJECT)
- audio: InstagramAudioSelectionInput
- collaborators: String
- firstComment: String
- geolocation: InstagramGeolocationInput
- isAiGenerated: Boolean
- link: String
- shouldShareToFeed: Boolean
- stickerFields: InstagramStickerFieldsInput
- trialReelGraduationStrategy: InstagramTrialReelGraduationStrategy
- type: PostType

## LinkedInPostMetadataInput (INPUT_OBJECT)
- annotations: AnnotationInputLinkedIn
- firstComment: String
- linkAttachment: LinkAttachmentInput

## MastodonPostMetadataInput (INPUT_OBJECT)
- spoilerText: String
- thread: ThreadedPostInput

## PinterestPostMetadataInput (INPUT_OBJECT)
- boardServiceId: String
- title: String
- url: String

## SubstackPostMetadataInput (INPUT_OBJECT)
- linkAttachment: LinkAttachmentInput

## ThreadsPostMetadataInput (INPUT_OBJECT)
- linkAttachment: LinkAttachmentInput
- locationId: String
- locationName: String
- thread: ThreadedPostInput
- topic: String
- type: PostType

## TikTokPostMetadataInput (INPUT_OBJECT)
- isAiGenerated: Boolean
- isBrandedContent: Boolean
- isBrandOrganic: Boolean
- title: String

## TwitterPostMetadataInput (INPUT_OBJECT)
- isAiGenerated: Boolean
- retweet: RetweetMetadataInput
- thread: ThreadedPostInput

## YoutubePostMetadataInput (INPUT_OBJECT)
- categoryId: String
- embeddable: Boolean
- isAiGenerated: Boolean
- license: YoutubeLicense
- madeForKids: Boolean
- notifySubscribers: Boolean
- privacy: YoutubePrivacy
- title: String
- type: PostType

## DocumentAssetInput (INPUT_OBJECT)
- id: AssetId
- title: String

## ImageAssetInput (INPUT_OBJECT)
- id: AssetId
- metadata: ImageMetadataInput

## VideoAssetInput (INPUT_OBJECT)
- id: AssetId
- metadata: VideoMetadataInput

## PostTypeFacebook (ENUM)
- enum post
- enum reel
- enum story

## PostTypeGoogleBusiness (ENUM)
- enum event
- enum offer
- enum whats_new

## InstagramAudioSelectionInput (INPUT_OBJECT)
- audioId: String
- audioVolume: Int
- creatorUsername: String
- displayArtist: String
- duration: Int
- title: String
- type: InstagramAudioType
- videoVolume: Int

## InstagramGeolocationInput (INPUT_OBJECT)
- id: String
- text: String

## InstagramStickerFieldsInput (INPUT_OBJECT)
- music: String
- other: String
- products: String
- text: String
- topics: String

## InstagramTrialReelGraduationStrategy (ENUM)
- enum automatic
- enum manual

## PostType (ENUM)
- enum carousel
- enum event
- enum ghost_post
- enum offer
- enum post
- enum reel
- enum regularVideo
- enum short
- enum story
- enum thread
- enum whats_new

## YoutubeLicense (ENUM)
- enum creativeCommon
- enum youtube

## YoutubePrivacy (ENUM)
- enum private
- enum public
- enum unlisted

## VideoMetadataInput (INPUT_OBJECT)
- thumbnailOffset: Int
- title: String

## InstagramAudioType (ENUM)
- enum music
- enum originalSound

## Queries: account, assets, dailyPostingLimits, channel, channels, aggregatedPostMetrics, snippets, collaborationNotes, post, posts, contentItem, contentItems, tag, tagsV2, selectableTeamMembers, instagramAudio, instagramAudioPreview, searchInstagramAudio, trendingInstagramAudio, instagramAudioCatalog, searchInstagramAudioCatalog, engagementById, engagementConversationById, engagementConversations, engagementCountsByChannelIds, engagementCountsByPostIds, engagementInboxByChannelIds, engagementInboxByPostIds, engagementOwnCountsByPostIds, engagementScoreForChannels, postsWithEngagements, configuration, postTemplateCatalog, postTemplateCatalogEntry, postTemplateTaxonomy, postTemplate, postTemplates, ideaGroups, ideas
## Mutations: createPinterestBoard, refreshPinterestBoards, createSnippet, deleteSnippet, updateSnippet, createCollaborationNote, deleteCollaborationNote, updateCollaborationNote, createPost, deletePost, editPost, movePostInQueue, publishPostNow, addPostToContentItem, createContentItem, createContentItemDraft, deleteContentItem, promoteContentItemDraftToPosts, removePostFromContentItem, updateContentItem, updateContentItemDraft, createTag, deleteTag, updateTag, replyToEngagement, undismissEngagement, dismissEngagement, reactToEngagement, dismissAllEngagementsByChannelIds, dismissAllEngagementsByPostId, shortenLink, createPostTemplate, deletePostTemplate, updatePostTemplate, createIdea
