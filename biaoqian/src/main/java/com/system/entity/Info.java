package com.system.entity;

import lombok.Data;
import java.util.Date;
import java.util.List;

@Data
public class Info {
    private Long id;
    private String title;
    private String content;
    private String coverImage;
    private Long categoryId;
    private Integer viewCount;
    private Integer status;
    private Date createTime;
    private Date updateTime;
    
    private Category category;
    private List<Tag> tags;
    private Boolean isFavorite;
}

