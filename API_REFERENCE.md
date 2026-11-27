# Devin's Nest API 接口文档

本文档描述了 Devin's Nest 后台管理系统所需的后端 API 接口。

## 1. 基础说明

- **Base URL**: `/api/v1`
- **认证方式**: Bearer Token (Header: `Authorization: Bearer <token>`)
- **数据格式**: JSON
- **响应结构**:

```typescript
interface ApiResponse<T> {
  code: number;      // 200: 成功, 非 200: 失败
  message: string;   // 提示信息
  data: T;           // 业务数据
}
```

## 2. 认证模块 (Auth)

### 2.1 获取RSA公钥
- **URL**: `/api/v1/backstage/auth/public-key`
- **Method**: `GET`
- **描述**: 获取RSA公钥，用于前端登录时加密密码。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 2.2 用户登录
- **URL**: `/api/v1/backstage/auth/login`
- **Method**: `POST`
- **描述**: 用户名密码登录，获取 Token。
密码应使用公钥加密（可选，支持明文兼容）。
- **请求参数**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 2.3 修改管理员密码
- **URL**: `/api/v1/backstage/auth/change-password`
- **Method**: `POST`
- **认证**: 已登录管理员的 Bearer Token，并验证当前密码。
- **请求参数**: `currentPassword`、`newPassword`；两者必须使用公钥接口返回的 RSA 公钥加密，服务端拒绝明文。
- **密码规则**: 新密码为 12–72 UTF-8 字节，且必须与当前密码不同。
- **成功后**: 客户端应清除当前会话并要求管理员重新登录。

```json
{
  "currentPassword": "<RSA encrypted password>",
  "newPassword": "<RSA encrypted password>"
}
```

### 2.4 获取当前用户信息
- **URL**: `/api/v1/backstage/auth/me`
- **Method**: `GET`
- **描述**: 校验 Token 有效性并获取用户信息。
In a real app, you would decode the token to get the user ID.
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 2.5 退出登录
- **URL**: `/api/v1/backstage/auth/logout`
- **Method**: `POST`
- **描述**: 退出登录 (Client side clears token).
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 3. 仪表盘 (Dashboard)

### 3.1 获取统计数据
- **URL**: `/api/v1/backstage/dashboard/stats`
- **Method**: `GET`
- **描述**: 获取首页所需的各项统计指标。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 4. 博客管理 (Blogs)

### 4.1 同步所有博客MD文件
- **URL**: `/api/v1/backstage/blogs/sync-md-files`
- **Method**: `POST`
- **描述**: 手动触发同步所有博客的Markdown文件到 /static/blogs/ 目录。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 4.2 获取博客列表
- **URL**: `/api/v1/backstage/blogs`
- **Method**: `GET`
- **描述**: 获取博客列表，支持分页和筛选。
- **Query 参数**:
  - `page`: - 
  - `pageSize`: - 
  - `status`: - 
  - `keyword`: - 
  - `categoryId`: - 
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 4.3 获取博客详情
- **URL**: `/api/v1/backstage/blogs/{id}`
- **Method**: `GET`
- **描述**: 获取博客详情。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 4.4 创建博客
- **URL**: `/api/v1/backstage/blogs/create`
- **Method**: `POST`
- **描述**: 创建新的博客文章。
- **请求参数**:
  ```json
  {
    "title": "string",
    "subtitle": "any",
    "cover": "any",
    "categoryId": "string",
    "tagIds": [
      "..."
    ],
    "status": "string",
    "content": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 4.5 更新博客
- **URL**: `/api/v1/backstage/blogs/update`
- **Method**: `POST`
- **描述**: 更新博客文章。
- **请求参数**:
  ```json
  {
    "title": "string",
    "subtitle": "any",
    "cover": "any",
    "categoryId": "string",
    "tagIds": [
      "..."
    ],
    "status": "string",
    "id": "string",
    "content": "any"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 4.6 删除博客
- **URL**: `/api/v1/backstage/blogs/delete`
- **Method**: `POST`
- **描述**: 删除博客文章。
- **请求参数**:
  ```json
  {
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 5. 碎片管理 (Snippets)

### 5.1 同步所有碎片MD文件
- **URL**: `/api/v1/backstage/snippets/sync-md-files`
- **Method**: `POST`
- **描述**: 手动触发同步所有碎片的Markdown文件到 /static/blogs/ 目录。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 5.2 获取碎片列表
- **URL**: `/api/v1/backstage/snippets`
- **Method**: `GET`
- **Query 参数**:
  - `page`: - 
  - `pageSize`: - 
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 5.3 获取碎片详情
- **URL**: `/api/v1/backstage/snippets/{id}`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 5.4 创建碎片
- **URL**: `/api/v1/backstage/snippets/create`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "title": "any",
    "subtitle": "any",
    "cover": "any",
    "content": [
      "..."
    ],
    "metadata": "...",
    "tags": [
      "..."
    ]
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 5.5 更新碎片
- **URL**: `/api/v1/backstage/snippets/update`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "title": "any",
    "subtitle": "any",
    "cover": "any",
    "content": [
      "..."
    ],
    "metadata": "...",
    "tags": [
      "..."
    ],
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 5.6 删除碎片
- **URL**: `/api/v1/backstage/snippets/delete`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 6. 分类与标签 (Taxonomy)

### 6.1 获取分类列表
- **URL**: `/api/v1/backstage/categories`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.2 创建分类
- **URL**: `/api/v1/backstage/categories/create`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "name": "string",
    "icon": "any",
    "color": "any"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.3 更新分类
- **URL**: `/api/v1/backstage/categories/update`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "name": "any",
    "icon": "any",
    "color": "any",
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.4 删除分类
- **URL**: `/api/v1/backstage/categories/delete`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.5 获取标签列表
- **URL**: `/api/v1/backstage/tags`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.6 创建标签
- **URL**: `/api/v1/backstage/tags/create`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "name": "string",
    "color": "any"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.7 更新标签
- **URL**: `/api/v1/backstage/tags/update`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "name": "any",
    "color": "any",
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 6.8 删除标签
- **URL**: `/api/v1/backstage/tags/delete`
- **Method**: `POST`
- **请求参数**:
  ```json
  {
    "id": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 7. 通用接口 (Common)

### 7.1 文件上传
- **URL**: `/api/v1/backstage/upload`
- **Method**: `POST`
- **描述**: 上传文件到服务器。
- **请求参数**:
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 8. AI 服务 (LLM)

### 8.1 Chat Completion
- **URL**: `/api/v1/ai/chat`
- **Method**: `POST`
- **描述**: Generate a chat completion using the configured LLM.
- **请求参数**:
  ```json
  {
    "messages": [
      "..."
    ],
    "model": "string",
    "temperature": 0.0
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 9. DevinNest 项目 (Projects)

### 9.1 Read Projects
- **URL**: `/api/v1/nest/projects/`
- **Method**: `GET`
- **描述**: Retrieve projects for the current user (DevinNest Web).
- **Query 参数**:
  - `skip`: - 
  - `limit`: - 
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 9.2 Create Project
- **URL**: `/api/v1/nest/projects/`
- **Method**: `POST`
- **描述**: Create a new project.
- **请求参数**:
  ```json
  {
    "id": 0,
    "name": "string",
    "description": "string",
    "owner": "string"
  }
  ```
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 10. Nest-home

### 10.1 获取最新文章
- **URL**: `/api/v1/nest/home/latest-articles`
- **Method**: `GET`
- **描述**: 获取首页展示的最新文章列表（最多4篇）。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 10.2 获取最新碎片
- **URL**: `/api/v1/nest/home/latest-snippets`
- **Method**: `GET`
- **描述**: 获取首页展示的最新日常碎片（最多4篇）。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 11. Nest-blog

### 11.1 获取博客文章列表
- **URL**: `/api/v1/nest/blog/list`
- **Method**: `GET`
- **Query 参数**:
  - `page`: 当前页码 
  - `pageSize`: 每页条数 
  - `categoryId`: 按分类ID筛选 
  - `tag`: 按标签名筛选 
  - `keyword`: 搜索关键词 
  - `year`: 按年份筛选 
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 11.2 获取分类统计列表
- **URL**: `/api/v1/nest/blog/categories`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 11.3 获取热门标签
- **URL**: `/api/v1/nest/blog/tags`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 11.4 获取博客详情
- **URL**: `/api/v1/nest/blog/{id}`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 12. DevinNest 碎片 (Snippets)

### 12.1 获取日常碎片时间轴
- **URL**: `/api/v1/nest/snippet/timeline`
- **Method**: `GET`
- **描述**: 获取日常碎片列表，按年份分组返回。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

### 12.2 获取日常碎片详情
- **URL**: `/api/v1/nest/snippet/{id}`
- **Method**: `GET`
- **描述**: 根据 ID 获取日常碎片详情。
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 13. Common

### 13.1 文件上传
- **URL**: `/api/v1/upload`
- **Method**: `POST`
- **描述**: 上传文件到服务器。
- **请求参数**:
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

## 14. Other

### 14.1 Root
- **URL**: `/`
- **Method**: `GET`
- **响应数据**:
  ```json
  {
    "code": 0,
    "message": "string",
    "data": "any"
  }
  ```

