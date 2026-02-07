import 'package:dio/dio.dart';

class ApiService {
  late final Dio _dio;
  final String baseUrl;
  final String token;

  ApiService({required this.baseUrl, required this.token}) {
    _dio = Dio(BaseOptions(
      baseUrl: baseUrl,
      headers: {'Authorization': 'Bearer $token'},
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 30),
    ));
  }

  Future<bool> healthCheck() async {
    try {
      final resp = await _dio.get('/api/health');
      return resp.statusCode == 200;
    } catch (_) {
      return false;
    }
  }

  Future<List<Map<String, dynamic>>> getConversations({
    int limit = 50,
    int offset = 0,
  }) async {
    final resp = await _dio.get('/api/conversations', queryParameters: {
      'limit': limit,
      'offset': offset,
    });
    return List<Map<String, dynamic>>.from(resp.data);
  }

  Future<List<Map<String, dynamic>>> getMessages(
    String chatId, {
    int limit = 50,
    int? before,
  }) async {
    final params = <String, dynamic>{'limit': limit};
    if (before != null) params['before'] = before;
    final resp = await _dio.get(
      '/api/conversations/$chatId/messages',
      queryParameters: params,
    );
    return List<Map<String, dynamic>>.from(resp.data);
  }

  Future<bool> sendMessage({
    required String recipient,
    String? text,
    String? attachmentRef,
    String? groupName,
  }) async {
    final resp = await _dio.post('/api/messages/send', data: {
      'recipient': recipient,
      if (text != null) 'text': text,
      if (attachmentRef != null) 'attachment_ref': attachmentRef,
      if (groupName != null) 'group_name': groupName,
    });
    return resp.data['ok'] == true;
  }

  Future<String?> uploadAttachment(String filePath, String fileName) async {
    final formData = FormData.fromMap({
      'file': await MultipartFile.fromFile(filePath, filename: fileName),
    });
    final resp = await _dio.post('/api/attachments/upload', data: formData);
    return resp.data['ref'];
  }
}
