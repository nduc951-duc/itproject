import unittest
from scripts.build_pilot_corpus import LeadTextParser


class PilotExtractionTests(unittest.TestCase):
    def parse(self, markup):
        parser = LeadTextParser()
        parser.feed(markup)
        return parser.paragraphs

    def test_reference_numbers_are_not_part_of_the_evidence(self):
        text = "Một đoạn văn bản dài đủ để giữ lại cho bộ dữ liệu tiếng Việt."
        self.assertEqual(self.parse("<p>" + text + "<sup>[1]</sup></p>"), [text])

    def test_parser_error_notice_is_not_article_content(self):
        self.assertEqual(self.parse(
            '<p><span class="error mw-ext-cite-error">'
            'Thông báo lỗi chú thích không phải nội dung bài viết để làm bằng chứng.'
            '</span></p>'), [])

    def test_table_is_deliberately_excluded_from_text_only_pilot(self):
        self.assertEqual(self.parse(
            "<table><tr><td><p>Một đoạn dài bên trong bảng không được lấy làm văn bản."
            "</p></td></tr></table>"), [])


if __name__ == "__main__":
    unittest.main()